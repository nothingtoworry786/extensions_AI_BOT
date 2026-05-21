/* ── Chrome Extension Messaging System ── */
import { ExtensionMessage, PageContent, MessageType } from "../types";

class MessagingService {
  private listeners: Map<MessageType, Set<(message: ExtensionMessage) => void>> = new Map();

  constructor() {
    this.initListener();
  }

  private initListener() {
    if (typeof chrome !== "undefined" && chrome.runtime?.onMessage) {
      chrome.runtime.onMessage.addListener(
        (message: ExtensionMessage, sender, sendResponse) => {
          const handlers = this.listeners.get(message.type);
          if (handlers) {
            handlers.forEach((handler) => handler(message));
          }

          switch (message.type) {
            case "PING":
              sendResponse({ type: "PONG", timestamp: new Date().toISOString() });
              return false;
            case "GET_PAGE_CONTENT":
              this.extractPageContent().then((content) => {
                sendResponse({
                  type: "PAGE_CONTENT",
                  payload: content,
                  timestamp: new Date().toISOString(),
                });
              }).catch((err) => {
                sendResponse({ error: String(err) });
              });
              return true; // Keep channel open for async response
            default:
              return false;
          }
        }
      );
    }
  }

  // ── Send Messages ──

  async sendMessage(type: MessageType, payload?: Record<string, unknown>): Promise<ExtensionMessage | undefined> {
    if (typeof chrome === "undefined" || !chrome.runtime?.sendMessage) {
      return undefined;
    }

    return new Promise((resolve) => {
      try {
        chrome.runtime.sendMessage(
          {
            type,
            payload,
            source: "sidebar",
            timestamp: new Date().toISOString(),
          } as ExtensionMessage,
          (response) => {
            if (chrome.runtime.lastError) {
              resolve(undefined);
              return;
            }
            resolve(response);
          }
        );
      } catch {
        resolve(undefined);
      }
    });
  }

  async sendToTab(tabId: number, type: MessageType, payload?: Record<string, unknown>): Promise<ExtensionMessage | undefined> {
    if (typeof chrome === "undefined" || !chrome.tabs?.sendMessage) {
      return undefined;
    }

    return new Promise((resolve) => {
      try {
        chrome.tabs.sendMessage(
          tabId,
          {
            type,
            payload,
            source: "background",
            timestamp: new Date().toISOString(),
          } as ExtensionMessage,
          (response) => {
            if (chrome.runtime.lastError) {
              resolve(undefined);
              return;
            }
            resolve(response);
          }
        );
      } catch {
        resolve(undefined);
      }
    });
  }

  // ── Message Listeners ──

  on(type: MessageType, handler: (message: ExtensionMessage) => void) {
    if (!this.listeners.has(type)) {
      this.listeners.set(type, new Set());
    }
    this.listeners.get(type)!.add(handler);
  }

  off(type: MessageType, handler: (message: ExtensionMessage) => void) {
    this.listeners.get(type)?.delete(handler);
  }

  // ── Content Extraction ──

  async getPageContent(): Promise<PageContent | null> {
    try {
      const response = await this.sendMessage("GET_PAGE_CONTENT");
      if (response?.payload) {
        return response.payload as unknown as PageContent;
      }
    } catch {
      // Fallback: extract directly
    }
    return this.extractPageContent();
  }

  async extractPageContent(): Promise<PageContent> {
    const article = document.querySelector("article");
    const main = document.querySelector("main");
    const body = document.body;

    // Get the most relevant content container
    const contentElement = article || main || body;

    // Remove unwanted elements
    const clone = contentElement.cloneNode(true) as HTMLElement;
    const removeSelectors = [
      "script", "style", "nav", "footer", "header",
      ".ad", ".advertisement", ".sidebar", ".comments",
      "noscript", "iframe", "svg",
    ];
    removeSelectors.forEach((selector) => {
      clone.querySelectorAll(selector).forEach((el) => el.remove());
    });

    const text = clone.textContent || "";
    const cleanText = text
      .replace(/\s+/g, " ")
      .replace(/\n\s*\n/g, "\n")
      .trim();

    return {
      url: window.location.href,
      title: document.title,
      content: cleanText.substring(0, 15000), // Limit to 15k chars
      selectedText: window.getSelection()?.toString() || undefined,
      metadata: {
        wordCount: cleanText.split(/\s+/).length,
        readingTime: Math.ceil(cleanText.split(/\s+/).length / 200),
        contentType: this.detectContentType(),
      },
    };
  }

  private detectContentType(): "article" | "video" | "documentation" | "github" | "other" {
    const url = window.location.href;
    const hostname = window.location.hostname;

    if (hostname.includes("youtube.com") || hostname.includes("youtu.be")) {
      return "video";
    }
    if (hostname.includes("github.com")) {
      return "github";
    }
    if (hostname.includes("docs.") || url.includes("/docs/")) {
      return "documentation";
    }
    if (document.querySelector("article")) {
      return "article";
    }
    return "other";
  }
}

export const messaging = new MessagingService();
export default messaging;
