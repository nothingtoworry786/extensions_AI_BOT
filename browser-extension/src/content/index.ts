/* ── Content Script ──
   Injected into web pages to interact with content.
   Handles page content extraction, text selection, and communication with the extension.
   Uses @mozilla/readability for clean article extraction when available.
*/

import { Readability } from "@mozilla/readability";
import { PageContent } from "../types";

console.log("Jarvis AI Assistant content script loaded");

// ── State ──
let isInitialized = false;
let selectedText = "";
let lastExtractedContent: string | null = null;

// ── Initialization ──
function initialize() {
  if (isInitialized) return;
  isInitialized = true;

  // Listen for text selection
  document.addEventListener("mouseup", handleTextSelection);
  document.addEventListener("keyup", handleTextSelection);

  // Listen for messages from background/sidebar
  chrome.runtime.onMessage.addListener(handleMessage);

  // Auto-extract content on page load and notify background
  setTimeout(() => {
    const content = extractPageContent();
    lastExtractedContent = content.content;
    safeSendMessage({
      type: "PAGE_CONTENT",
      payload: content,
      source: "content",
      timestamp: new Date().toISOString(),
    });
  }, 500);

  // Notify background that content script is ready
  safeSendMessage({
    type: "CONTENT_SCRIPT_READY",
    payload: { url: window.location.href },
    source: "content",
    timestamp: new Date().toISOString(),
  });
}

// ── Text Selection ──
function handleTextSelection() {
  const selection = window.getSelection();
  selectedText = selection?.toString().trim() || "";

  if (selectedText) {
    safeSendMessage({
      type: "SELECTED_TEXT",
      payload: {
        text: selectedText.substring(0, 1000),
        url: window.location.href,
      },
      source: "content",
      timestamp: new Date().toISOString(),
    });
  }
}

// ── Safe Message Sender (handles missing receivers gracefully) ──
function safeSendMessage(message: any) {
  try {
    chrome.runtime.sendMessage(message).catch(() => {
      // Receiving end does not exist — ignore
    });
  } catch {
    // Extension context invalidated — ignore
  }
}

// ── Message Handler ──
function handleMessage(
  message: any,
  sender: chrome.runtime.MessageSender,
  sendResponse: (response?: any) => void
) {
  switch (message.type) {
    case "GET_PAGE_CONTENT":
      // Use setTimeout to handle async extraction while keeping the channel open
      setTimeout(() => {
        const content = extractPageContent();
        sendResponse({
          type: "PAGE_CONTENT",
          payload: content,
          source: "content",
          timestamp: new Date().toISOString(),
        });
      }, 0);
      return true; // Keep channel open for async response

    case "GET_SELECTED_TEXT":
      sendResponse({
        type: "SELECTED_TEXT",
        payload: { text: selectedText },
        source: "content",
        timestamp: new Date().toISOString(),
      });
      break;

    case "HIGHLIGHT_TEXT":
      highlightText(message.payload?.text || "");
      sendResponse({ success: true });
      break;

    default:
      sendResponse({ received: true });
  }
  return false; // Channel can close for sync responses
}

// ── Page Content Extraction (with Readability) ──
function extractPageContent() {
  const url = window.location.href;
  const title = document.title;
  const selectedText = window.getSelection()?.toString() || "";
  const pageType = detectContentType();

  let content = "";
  let metadata: PageContent["metadata"] = {};

  // Try Readability first for cleaner extraction
  try {
    const documentClone = document.cloneNode(true) as Document;
    const reader = new Readability(documentClone);
    const article = reader.parse();

    if (article && article.textContent && article.textContent.length > 100) {
      content = article.textContent
        .replace(/\s+/g, " ")
        .replace(/\n\s*\n/g, "\n")
        .trim();
      metadata = {
        author: article.byline || undefined,
        siteName: article.siteName || undefined,
        excerpt: article.excerpt || undefined,
        wordCount: article.textContent.split(/\s+/).length,
        readingTime: Math.ceil(article.textContent.split(/\s+/).length / 200),
        contentType: pageType as "article" | "video" | "documentation" | "github" | "pdf" | "webpage" | "other",
        source: "readability",
      };
    }
  } catch (e) {
    // Readability failed, fall through to manual extraction
    console.warn("Readability extraction failed, using fallback:", e);
  }

  // Fallback: manual extraction
  if (!content) {
    const article = document.querySelector("article");
    const main = document.querySelector("main");
    const body = document.body;

    const contentElement = article || main || body;
    const clone = contentElement.cloneNode(true) as HTMLElement;

    // Remove unwanted elements
    const removeSelectors = [
      "script", "style", "nav", "footer", "header",
      ".ad", ".advertisement", ".sidebar", ".comments",
      "noscript", "iframe", "svg", ".cookie-banner",
      ".popup", ".modal", "[aria-hidden=true]",
    ];

    removeSelectors.forEach((selector) => {
      try {
        clone.querySelectorAll(selector).forEach((el) => el.remove());
      } catch {}
    });

    const text = clone.textContent || "";
    content = text.replace(/\s+/g, " ").replace(/\n\s*\n/g, "\n").trim();
    metadata = {
      wordCount: content.split(/\s+/).length,
      readingTime: Math.ceil(content.split(/\s+/).length / 200),
      contentType: pageType as "article" | "video" | "documentation" | "github" | "pdf" | "webpage" | "other",
      source: "manual",
    };
  }

  return {
    url,
    title,
    content: content.substring(0, 15000),
    selectedText,
    metadata,
  };
}

function detectContentType(): "article" | "video" | "documentation" | "github" | "pdf" | "webpage" {
  const url = window.location.href;
  const hostname = window.location.hostname;

  if (hostname.includes("youtube.com") || hostname.includes("youtu.be")) return "video";
  if (hostname.includes("github.com")) return "github";
  if (hostname.includes("docs.") || url.includes("/docs/") || url.includes("/documentation/")) return "documentation";
  if (url.endsWith(".pdf")) return "pdf";
  if (document.querySelector("article")) return "article";
  if (hostname.includes("wikipedia.org")) return "article";
  if (hostname.includes("medium.com") || hostname.includes("dev.to") || hostname.includes("hashnode.com")) return "article";
  if (hostname.includes("news.") || hostname.includes("blog.")) return "article";
  return "webpage";
}

// ── Text Highlighting ──
function highlightText(text: string) {
  if (!text) return;

  const body = document.body;
  const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT, null);

  const nodes: Text[] = [];
  while (walker.nextNode()) {
    nodes.push(walker.currentNode as Text);
  }

  for (const node of nodes) {
    if (node.textContent?.toLowerCase().includes(text.toLowerCase())) {
      const span = document.createElement("span");
      span.style.backgroundColor = "rgba(99, 102, 241, 0.3)";
      span.style.borderRadius = "2px";
      span.style.padding = "0 2px";
      span.textContent = node.textContent;
      node.parentNode?.replaceChild(span, node);
      break;
    }
  }
}

// ── Initialize ──
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initialize);
} else {
  initialize();
}

export {};
