/* ── API Service for backend communication ── */
import { AuthState, ChatMessage, Conversation, Note, ResearchProject, ToolDefinition, ToolExecutionResult, AppSettings, AutonomousResponse } from "../types";

const DEFAULT_API_URL = "http://localhost:8000";

class ApiService {
  private baseUrl: string = DEFAULT_API_URL;
  private token: string | null = null;

  constructor() {
    this.loadSettings();
  }

  private async loadSettings() {
    try {
      const { settings } = await chrome.storage.local.get("settings");
      if (settings?.apiUrl) {
        this.baseUrl = settings.apiUrl;
      }
    } catch {
      // Extension context may not be available
    }
  }

  setToken(token: string) {
    this.token = token;
  }

  clearToken() {
    this.token = null;
  }

  private getHeaders(): Record<string, string> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (this.token) {
      headers["Authorization"] = `Bearer ${this.token}`;
    }
    return headers;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    const response = await fetch(url, {
      ...options,
      headers: {
        ...this.getHeaders(),
        ...(options.headers as Record<string, string>),
      },
    });

    if (!response.ok) {
      const error = await response.text();
      throw new Error(`API Error (${response.status}): ${error}`);
    }

    return response.json() as Promise<T>;
  }

  // ── Auth ──
  async register(email: string, username: string, password: string, fullName?: string) {
    return this.request<{ access_token: string; user: Record<string, unknown> }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, username, password, full_name: fullName }),
    });
  }

  async login(email: string, password: string) {
    return this.request<{ access_token: string; user: Record<string, unknown> }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  }

  async getProfile() {
    return this.request<Record<string, unknown>>("/api/auth/me");
  }

  async logout() {
    return this.request<{ message: string }>("/api/auth/logout", { method: "POST" });
  }

  // ── Chat (Autonomous — mode auto-detected by backend) ──
  async sendMessage(
    message: string,
    conversationId?: string,
    mode?: string,
    context?: Record<string, unknown>
  ) {
    return this.request<AutonomousResponse>("/api/chat/send", {
      method: "POST",
      body: JSON.stringify({
        message,
        conversation_id: conversationId,
        mode: mode || undefined,  // Optional — backend auto-detects
        context_data: context,
      }),
    });
  }

  async getConversations(limit: number = 20, offset: number = 0) {
    return this.request<{ conversations: Conversation[] }>(`/api/chat/conversations?limit=${limit}&offset=${offset}`);
  }

  async getConversation(id: string) {
    return this.request<Conversation>(`/api/chat/conversations/${id}`);
  }

  async deleteConversation(id: string) {
    return this.request<{ message: string }>(`/api/chat/conversations/${id}`, { method: "DELETE" });
  }

  // ── Notes ──
  async createNote(title: string, content: string, tags: string[] = [], sourceUrl?: string) {
    return this.request<Note>("/api/notes", {
      method: "POST",
      body: JSON.stringify({ title, content, tags, source_url: sourceUrl }),
    });
  }

  async getNotes(limit: number = 50, offset: number = 0) {
    return this.request<{ notes: Note[] }>(`/api/notes?limit=${limit}&offset=${offset}`);
  }

  async updateNote(id: string, data: Partial<Note>) {
    return this.request<{ message: string }>(`/api/notes/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    });
  }

  async deleteNote(id: string) {
    return this.request<{ message: string }>(`/api/notes/${id}`, { method: "DELETE" });
  }

  // ── Research ──
  async createResearchProject(title: string, query: string, description?: string) {
    return this.request<ResearchProject>("/api/research/projects", {
      method: "POST",
      body: JSON.stringify({ title, query, description }),
    });
  }

  async getResearchProjects() {
    return this.request<{ projects: ResearchProject[] }>("/api/research/projects");
  }

  async executeResearch(projectId: string) {
    return this.request<{ message: string; status: string }>(`/api/research/projects/${projectId}/execute`, {
      method: "POST",
    });
  }

  // ── Tools ──
  async listTools() {
    return this.request<{ tools: ToolDefinition[] }>("/api/tools");
  }

  async executeTool(toolName: string, params: Record<string, unknown> = {}) {
    return this.request<ToolExecutionResult>("/api/tools/execute", {
      method: "POST",
      body: JSON.stringify({ tool_name: toolName, params }),
    });
  }

  // ── Summarize ──
  async summarizePage(title: string, url: string, content: string, pageType: string = "webpage") {
    return this.request<{
      summary: string;
      conversation_id: string;
      page_type: string;
      title: string;
      url: string;
      tokens_used: number;
    }>("/api/chat/summarize", {
      method: "POST",
      body: JSON.stringify({ title, url, content, page_type: pageType }),
    });
  }

  async summarizePageStream(
    title: string,
    url: string,
    content: string,
    pageType: string,
    onChunk: (chunk: string) => void,
    onMeta?: (meta: { conversation_id: string; page_type: string }) => void,
    onDone?: (fullResponse: string) => void,
    onError?: (error: string) => void,
    signal?: AbortSignal
  ): Promise<void> {
    const endpoint = `${this.baseUrl}/api/chat/summarize/stream`;

    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
      },
      body: JSON.stringify({ title, url, content, page_type: pageType }),
      signal,
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`API Error (${response.status}): ${errorText}`);
    }

    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error("Response body is not readable");
    }

    const decoder = new TextDecoder();
    let buffer = "";
    let fullContent = "";

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        // Parse SSE events from buffer
        const lines = buffer.split("\n");
        buffer = lines.pop() || ""; // Keep incomplete line in buffer

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            const data = line.slice(6).trim();
            if (!data) continue;

            try {
              const parsed = JSON.parse(data);
              if (parsed.type === "summary_chunk" && parsed.content) {
                fullContent += parsed.content;
                onChunk(parsed.content);
              } else if (parsed.type === "summary_meta" && onMeta) {
                onMeta({
                  conversation_id: parsed.conversation_id,
                  page_type: parsed.page_type,
                });
              } else if (parsed.type === "summary_done" && onDone) {
                onDone(fullContent);
              } else if (parsed.type === "summary_error" && onError) {
                onError(parsed.error || "Unknown streaming error");
              }
            } catch {
              // Skip malformed JSON
            }
          }
        }
      }
    } catch (err) {
      if (onError && !(err as Error).name?.includes("Abort")) {
        onError((err as Error).message);
      }
    }
  }

  // ── Health ──
  async healthCheck() {
    return this.request<{ status: string }>("/api/health");
  }
}

export const api = new ApiService();
export default api;
