/* ── Background Service Worker ── */
import { ExtensionMessage, PageContent } from "../types";

let wsConnection: WebSocket | null = null;
let currentSessionId: string = crypto.randomUUID();
let currentTabId: number | null = null;
let latestPageContent: PageContent | null = null;

// ── Extension Installation ──
chrome.runtime.onInstalled.addListener((details) => {
  if (details.reason === "install") {
    chrome.sidePanel.setOptions({
      path: "sidepanel.html",
      enabled: true,
    });
    console.log("Jarvis AI Assistant installed successfully");
  }
});

// ── Tab Management ──
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  currentTabId = activeInfo.tabId;
  const tab = await chrome.tabs.get(activeInfo.tabId);
  notifyTabChanged(tab);
});

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === "complete" && tabId === currentTabId) {
    notifyTabChanged(tab);
  }
});

async function notifyTabChanged(tab: chrome.tabs.Tab) {
  if (!tab.url || !tab.id) return;

  // Extract page content from the active tab
  try {
    await extractAndSendPageContent(tab.id);
  } catch {
    // Content script may not be ready
  }

  safeSendMessage({
    type: "TAB_UPDATED",
    payload: {
      url: tab.url,
      title: tab.title || "",
      tabId: tab.id,
    },
    source: "background",
    timestamp: new Date().toISOString(),
  });
}

// ── WebSocket Connection ──
function connectWebSocket(sessionId: string, token?: string) {
  const wsUrl = token
    ? `ws://localhost:8000/ws/${sessionId}?token=${token}`
    : `ws://localhost:8000/ws/${sessionId}`;

  try {
    wsConnection = new WebSocket(wsUrl);

    wsConnection.onopen = () => {
      console.log("WebSocket connected");
      wsConnection?.send(
        JSON.stringify({
          type: "ping",
          timestamp: new Date().toISOString(),
        })
      );
    };

    wsConnection.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        // Forward to sidebar
        safeSendMessage({
          type: data.type === "stream_chunk" ? "STREAM_CHUNK" : "AGENT_EVENT",
          payload: data,
          source: "background",
          timestamp: new Date().toISOString(),
        });
      } catch {
        console.warn("Failed to parse WebSocket message");
      }
    };

    wsConnection.onclose = () => {
      console.log("WebSocket disconnected");
      wsConnection = null;
      // Auto-reconnect after 5 seconds
      setTimeout(() => connectWebSocket(sessionId, token), 5000);
    };

    wsConnection.onerror = (error) => {
      console.error("WebSocket error:", error);
    };
  } catch (error) {
    console.error("Failed to connect WebSocket:", error);
  }
}

// ── Safe Message Sender (handles missing receivers gracefully) ──
function safeSendMessage(message: ExtensionMessage) {
  try {
    chrome.runtime.sendMessage(message).catch(() => {
      // Receiving end does not exist — ignore
    });
  } catch {
    // Extension context invalidated — ignore
  }
}

// ── Message Handling ──
chrome.runtime.onMessage.addListener(
  (message: ExtensionMessage, sender, sendResponse) => {
    switch (message.type) {
      case "PING":
        sendResponse({ type: "PONG", timestamp: new Date().toISOString() });
        return false;

      case "GET_PAGE_CONTENT":
        getCurrentPageContent().then((content) => {
          sendResponse({
            type: "PAGE_CONTENT",
            payload: content,
            source: "background",
            timestamp: new Date().toISOString(),
          });
        }).catch((err) => {
          sendResponse({ error: String(err) });
        });
        return true; // Async response

      case "EXTRACT_CONTENT":
        extractAndStoreContent().then(() => {
          sendResponse({ success: true });
        }).catch((err) => {
          sendResponse({ error: String(err) });
        });
        return true; // Async response

      case "CONNECT_WS":
        if (message.payload?.sessionId) {
          currentSessionId = message.payload.sessionId as string;
          connectWebSocket(
            currentSessionId,
            message.payload?.token as string | undefined
          );
        }
        sendResponse({ success: true });
        return false;

      default:
        sendResponse({ received: true });
        return false;
    }
  }
);

// ── Content Extraction ──
async function getCurrentPageContent(): Promise<PageContent | null> {
  try {
    const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
    const tab = tabs[0];

    if (!tab.id || !tab.url) return null;

    const result = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => {
        const article = document.querySelector("article");
        const main = document.querySelector("main");
        const body = document.body;
        const contentElement = article || main || body;

        const clone = contentElement.cloneNode(true) as HTMLElement;
        const removeSelectors = [
          "script", "style", "nav", "footer", "header",
          ".ad", ".advertisement", ".sidebar", ".comments",
          "noscript", "iframe",
        ];
        removeSelectors.forEach((selector) => {
          clone.querySelectorAll(selector).forEach((el) => el.remove());
        });

        return clone.textContent?.replace(/\s+/g, " ").trim() || "";
      },
    });

    const content = result?.[0]?.result || "";
    const selectedText = await getSelectedText(tab.id);

    const pageContent: PageContent = {
      url: tab.url,
      title: tab.title || "",
      content: content.substring(0, 15000),
      selectedText: selectedText || undefined,
    };

    latestPageContent = pageContent;
    return pageContent;
  } catch (error) {
    console.error("Failed to extract page content:", error);
    return null;
  }
}

async function getSelectedText(tabId: number): Promise<string> {
  try {
    const result = await chrome.scripting.executeScript({
      target: { tabId },
      func: () => window.getSelection()?.toString() || "",
    });
    return result?.[0]?.result || "";
  } catch {
    return "";
  }
}

async function extractAndSendPageContent(tabId: number) {
  try {
    const result = await chrome.scripting.executeScript({
      target: { tabId },
      func: () => {
        try {
          const article = document.querySelector("article");
          const main = document.querySelector("main");
          const body = document.body;
          const contentElement = article || main || body;

          const clone = contentElement.cloneNode(true) as HTMLElement;
          const removeSelectors = [
            "script", "style", "nav", "footer", "header",
            ".ad", ".advertisement", ".sidebar", ".comments",
            "noscript", "iframe",
          ];
          removeSelectors.forEach((selector) => {
            try {
              clone.querySelectorAll(selector).forEach((el) => el.remove());
            } catch {}
          });

          const text = clone.textContent || "";
          const cleanText = text.replace(/\s+/g, " ").trim();
          const contentType = detectPageType();
          return {
            url: window.location.href,
            title: document.title,
            content: cleanText.substring(0, 15000),
            selectedText: window.getSelection()?.toString() || undefined,
            metadata: {
              wordCount: cleanText.split(/\s+/).length,
              readingTime: Math.ceil(cleanText.split(/\s+/).length / 200),
              contentType,
              source: "manual",
            },
          };

          function detectPageType(): string {
            const url = window.location.href;
            const hostname = window.location.hostname;
            if (hostname.includes("youtube.com") || hostname.includes("youtu.be")) return "video";
            if (hostname.includes("github.com")) return "github";
            if (hostname.includes("docs.") || url.includes("/docs/") || url.includes("/documentation/")) return "documentation";
            if (url.endsWith(".pdf")) return "pdf";
            if (document.querySelector("article")) return "article";
            return "webpage";
          }
        } catch {
          return null;
        }
      },
    });

    const content = result?.[0]?.result;
    if (content) {
      latestPageContent = content as PageContent;
      // Forward to sidebar
      safeSendMessage({
        type: "PAGE_CONTENT",
        payload: content,
        source: "background",
        timestamp: new Date().toISOString(),
      });
    }
  } catch {
    // Content script not injected
  }
}

async function extractAndStoreContent() {
  const content = await getCurrentPageContent();
  if (content) {
    try {
      await chrome.storage.local.set({
        lastPageContent: content,
        lastContentTime: Date.now(),
      });
    } catch {
      console.warn("Failed to store page content");
    }
  }
}

// ── Action Button ──
chrome.action.onClicked.addListener((tab) => {
  chrome.sidePanel.open({ tabId: tab.id! });
});

// ── Periodic Heartbeat ──
setInterval(() => {
  if (wsConnection?.readyState === WebSocket.OPEN) {
    wsConnection.send(
      JSON.stringify({
        type: "ping",
        timestamp: new Date().toISOString(),
      })
    );
  }
}, 30000);

export {};
