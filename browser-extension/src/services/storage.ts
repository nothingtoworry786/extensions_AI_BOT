/* ── Browser Storage Service ── */
import { AppSettings, AuthState, Conversation, Note, DEFAULT_SETTINGS } from "../types";

class StorageService {
  private prefix = "jarvis_";

  private async get<T>(key: string): Promise<T | undefined> {
    try {
      const result = await chrome.storage.local.get(`${this.prefix}${key}`);
      return result[`${this.prefix}${key}`] as T | undefined;
    } catch {
      return undefined;
    }
  }

  private async set(key: string, value: unknown): Promise<void> {
    try {
      await chrome.storage.local.set({ [`${this.prefix}${key}`]: value });
    } catch {
      console.warn(`Failed to save ${key} to storage`);
    }
  }

  private async remove(key: string): Promise<void> {
    try {
      await chrome.storage.local.remove(`${this.prefix}${key}`);
    } catch {
      console.warn(`Failed to remove ${key} from storage`);
    }
  }

  // ── Settings ──
  async getSettings(): Promise<AppSettings> {
    const settings = await this.get<AppSettings>("settings");
    return { ...DEFAULT_SETTINGS, ...settings };
  }

  async saveSettings(settings: Partial<AppSettings>): Promise<AppSettings> {
    const current = await this.getSettings();
    const updated = { ...current, ...settings };
    await this.set("settings", updated);
    // Notify other parts of the extension
    this.notifySettingsChanged(updated);
    return updated;
  }

  private async notifySettingsChanged(settings: AppSettings) {
    try {
      await chrome.runtime.sendMessage({
        type: "SETTINGS_UPDATED",
        payload: settings,
        source: "storage",
        timestamp: new Date().toISOString(),
      });
    } catch {
      // Extension context may not be available
    }
  }

  // ── Auth ──
  async getAuthState(): Promise<AuthState | null> {
    return (await this.get<AuthState>("auth")) || null;
  }

  async saveAuthState(auth: AuthState): Promise<void> {
    await this.set("auth", auth);
  }

  async clearAuthState(): Promise<void> {
    await this.remove("auth");
  }

  // ── Conversations ──
  async getConversations(): Promise<Conversation[]> {
    return (await this.get<Conversation[]>("conversations")) || [];
  }

  async saveConversations(conversations: Conversation[]): Promise<void> {
    await this.set("conversations", conversations);
  }

  async addConversation(conversation: Conversation): Promise<void> {
    const conversations = await this.getConversations();
    conversations.unshift(conversation);
    await this.saveConversations(conversations.slice(0, 50)); // Keep last 50
  }

  async updateConversation(updated: Conversation): Promise<void> {
    const conversations = await this.getConversations();
    const index = conversations.findIndex((c) => c.id === updated.id);
    if (index !== -1) {
      conversations[index] = updated;
      await this.saveConversations(conversations);
    }
  }

  async deleteConversation(id: string): Promise<void> {
    const conversations = await this.getConversations();
    await this.saveConversations(conversations.filter((c) => c.id !== id));
  }

  // ── Notes ──
  async getNotes(): Promise<Note[]> {
    return (await this.get<Note[]>("notes")) || [];
  }

  async saveNotes(notes: Note[]): Promise<void> {
    await this.set("notes", notes);
  }

  async addNote(note: Note): Promise<void> {
    const notes = await this.getNotes();
    notes.unshift(note);
    await this.saveNotes(notes);
  }

  async deleteNote(id: string): Promise<void> {
    const notes = await this.getNotes();
    await this.saveNotes(notes.filter((n) => n.id !== id));
  }

  // ── Cache ──
  async getCache<T>(key: string): Promise<T | null> {
    const cache = await this.get<{ data: T; expiry: number }>(`cache_${key}`);
    if (cache && cache.expiry > Date.now()) {
      return cache.data;
    }
    return null;
  }

  async setCache<T>(key: string, data: T, ttlMinutes: number = 30): Promise<void> {
    await this.set(`cache_${key}`, {
      data,
      expiry: Date.now() + ttlMinutes * 60 * 1000,
    });
  }

  async clearCache(): Promise<void> {
    try {
      const all = await chrome.storage.local.get(null);
      const cacheKeys = Object.keys(all).filter((k) => k.startsWith(`${this.prefix}cache_`));
      await chrome.storage.local.remove(cacheKeys);
    } catch {
      console.warn("Failed to clear cache");
    }
  }

  // ── Clear All ──
  async clearAll(): Promise<void> {
    try {
      await chrome.storage.local.clear();
    } catch {
      console.warn("Failed to clear storage");
    }
  }
}

export const storage = new StorageService();
export default storage;
