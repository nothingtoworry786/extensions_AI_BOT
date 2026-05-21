/* ── Core Message Types ── */
export interface ExtensionMessage {
  type: MessageType;
  payload?: Record<string, unknown>;
  source?: "content" | "background" | "sidebar" | "popup";
  timestamp?: string;
}

export type MessageType =
  | "PAGE_CONTENT"
  | "SELECTED_TEXT"
  | "TAB_UPDATED"
  | "GET_PAGE_CONTENT"
  | "EXTRACT_CONTENT"
  | "SUMMARIZE_PAGE"
  | "ANALYZE_PAGE"
  | "TOOL_EXECUTE"
  | "TOOL_RESULT"
  | "SETTINGS_UPDATED"
  | "AUTH_STATE"
  | "STREAM_CHUNK"
  | "STREAM_DONE"
  | "AGENT_EVENT"
  | "CONNECT_WS"
  | "PING"
  | "PONG"
  | "CONTENT_SCRIPT_READY"
  | "GET_SELECTED_TEXT"
  | "HIGHLIGHT_TEXT";

/* ── Page Content Types ── */
export interface PageContent {
  url: string;
  title: string;
  content: string;
  selectedText?: string;
  metadata?: {
    author?: string;
    publishDate?: string;
    wordCount?: number;
    readingTime?: number;
    contentType?: PageType | "other";
    siteName?: string;
    excerpt?: string;
    source?: "readability" | "manual";
  };
}

/* ── Chat Types ── */
export interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export interface Conversation {
  id: string;
  title: string;
  mode: ChatMode;
  messages: ChatMessage[];
  createdAt: string;
  updatedAt: string;
}

export type ChatMode = "chat" | "research" | "lecture" | "coding" | "browser";

/* ── Tool Types ── */
export interface ToolDefinition {
  name: string;
  description: string;
  parameters: ToolParameter[];
}

export interface ToolParameter {
  name: string;
  type: string;
  description: string;
  required: boolean;
}

export interface ToolExecutionResult {
  tool: string;
  result: Record<string, unknown>;
  error?: string;
}

/* ── Note Types ── */
export interface Note {
  id: string;
  title: string;
  content: string;
  sourceUrl?: string;
  sourceTitle?: string;
  tags: string[];
  isPinned: boolean;
  createdAt: string;
  updatedAt: string;
}

/* ── Research Types ── */
export interface ResearchProject {
  id: string;
  title: string;
  query: string;
  status: "draft" | "in_progress" | "completed" | "failed";
  sources: ResearchSource[];
  findings: ResearchFinding[];
  createdAt: string;
}

export interface ResearchSource {
  id: string;
  url: string;
  title?: string;
  contentType?: string;
  relevanceScore: number;
}

export interface ResearchFinding {
  id: string;
  keyFinding: string;
  context?: string;
  importance: "high" | "medium" | "low";
  tags: string[];
}

/* ── Summary Types ── */
export interface PageSummary {
  summary: string;
  conversation_id: string;
  page_type: PageType;
  title: string;
  url: string;
  isLoading: boolean;
  error?: string;
}

export type PageType = "article" | "video" | "documentation" | "github" | "pdf" | "webpage";

/* ── Settings Types ── */
export interface AppSettings {
  theme: "dark" | "light" | "system";
  apiUrl: string;
  apiKey?: string;
  autoSummarize: boolean;
  enableResearchMode: boolean;
  enableLectureMode: boolean;
  enableCodingMode: boolean;
  fontSize: "small" | "medium" | "large";
  sidebarPosition: "left" | "right";
  streamingEnabled: boolean;
  saveHistory: boolean;
}

export const DEFAULT_SETTINGS: AppSettings = {
  theme: "dark",
  apiUrl: "http://localhost:8000",
  apiKey: undefined,
  autoSummarize: false,
  enableResearchMode: true,
  enableLectureMode: true,
  enableCodingMode: true,
  fontSize: "medium",
  sidebarPosition: "right",
  streamingEnabled: true,
  saveHistory: true,
};

/* ── Intent / Workflow Types ── */
export interface DetectedIntent {
  intent: string;
  confidence: number;
  reasoning: string;
}

export interface AutonomousResponse {
  conversation_id: string;
  message_id: string;
  response: string;
  tokens_used: number;
  detected_intent?: DetectedIntent | null;
  detected_agent?: string | null;
  detected_workflow?: string | null;
}

export type IntentType =
  | "summarize"
  | "research"
  | "coding"
  | "lecture"
  | "note_taking"
  | "tool_execution"
  | "productivity"
  | "transcript_analysis"
  | "resource_discovery"
  | "general_chat"
  | "explain"
  | "compare"
  | "analyze_code"
  | "debug"
  | "search";

export type WorkflowType =
  | "quick_answer"
  | "deep_research"
  | "code_review"
  | "tutorial"
  | "page_summary"
  | "comparison"
  | "brainstorm"
  | "transcript"
  | "note";

// ── Intent Display Config ──
export const INTENT_DISPLAY: Record<string, { icon: string; label: string; color: string }> = {
  summarize: { icon: "📄", label: "Summarizing", color: "text-blue-400" },
  research: { icon: "🔍", label: "Researching", color: "text-emerald-400" },
  coding: { icon: "💻", label: "Coding", color: "text-purple-400" },
  lecture: { icon: "📚", label: "Teaching", color: "text-amber-400" },
  explain: { icon: "💡", label: "Explaining", color: "text-cyan-400" },
  compare: { icon: "⚖️", label: "Comparing", color: "text-orange-400" },
  analyze_code: { icon: "🔬", label: "Analyzing Code", color: "text-pink-400" },
  debug: { icon: "🐛", label: "Debugging", color: "text-red-400" },
  note_taking: { icon: "📝", label: "Taking Notes", color: "text-yellow-400" },
  transcript_analysis: { icon: "🎬", label: "Analyzing Transcript", color: "text-rose-400" },
  resource_discovery: { icon: "🎯", label: "Finding Resources", color: "text-teal-400" },
  search: { icon: "🔎", label: "Searching", color: "text-sky-400" },
  general_chat: { icon: "💬", label: "Chatting", color: "text-gray-400" },
};

/* ── Auth Types ── */
export interface AuthState {
  isAuthenticated: boolean;
  token?: string;
  user?: {
    id: string;
    email: string;
    username: string;
    fullName?: string;
  };
}

/* ── WebSocket Event Types ── */
export interface WebSocketEvent {
  type: "stream_chunk" | "agent_event" | "connection_established" | "error";
  data: Record<string, unknown>;
  timestamp: string;
}
