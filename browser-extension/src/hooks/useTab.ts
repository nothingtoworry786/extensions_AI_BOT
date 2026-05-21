/* ── Tab Hook for Browser Tab Information ── */
import { useState, useEffect, useCallback, useRef } from "react";
import { PageContent, PageSummary, PageType } from "../types";
import messaging from "../services/messaging";
import api from "../services/api";

interface UseTabReturn {
  currentTab: { url: string; title: string; id?: number } | null;
  pageContent: PageContent | null;
  selectedText: string;
  isLoading: boolean;
  pageSummary: PageSummary | null;
  isSummarizing: boolean;
  refreshPageContent: () => Promise<void>;
  captureSelectedText: () => void;
  triggerSummarize: () => Promise<void>;
}

export function useTab(): UseTabReturn {
  const [currentTab, setCurrentTab] = useState<{ url: string; title: string; id?: number } | null>(null);
  const [pageContent, setPageContent] = useState<PageContent | null>(null);
  const [selectedText, setSelectedText] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [pageSummary, setPageSummary] = useState<PageSummary | null>(null);
  const [isSummarizing, setIsSummarizing] = useState(false);
  const lastSummarizedUrl = useRef<string>("");
  const abortControllerRef = useRef<AbortController | null>(null);
  const pendingContentRef = useRef<PageContent | null>(null);
  const triggerSummarizeRef = useRef<(content: PageContent) => Promise<void>>(async () => {});

  const cancelCurrentStream = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
  }, []);

  // Listen for tab changes and page content from background
  useEffect(() => {
    const handleMessage = (message: any) => {
      if (message.type === "TAB_UPDATED") {
        const newUrl = message.payload?.url;
        const newTitle = message.payload?.title;
        setCurrentTab({
          url: newUrl,
          title: newTitle,
          id: message.payload?.tabId,
        });
        // Reset summary when tab changes to a different URL
        if (newUrl !== lastSummarizedUrl.current) {
          setPageSummary(null);
        }
      }

      if (message.type === "PAGE_CONTENT" && message.payload) {
        const content = message.payload as PageContent;
        setPageContent(content);
        // Auto-trigger summarization for new pages
        const url = content.url;
        if (url && url !== lastSummarizedUrl.current && content.content?.length > 50) {
          // Cancel any in-progress stream and immediately start new summary
          cancelCurrentStream();
          triggerSummarizeRef.current(content);
        }
      }
    };

    if (chrome.runtime?.onMessage) {
      chrome.runtime.onMessage.addListener(handleMessage);
      return () => {
        chrome.runtime.onMessage.removeListener(handleMessage);
        // Clean up any in-progress stream on unmount
        cancelCurrentStream();
      };
    }
  }, [cancelCurrentStream]);

  // Get initial tab info
  useEffect(() => {
    getInitialTabInfo();
  }, []);

  const getInitialTabInfo = async () => {
    try {
      const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
      const tab = tabs[0];
      if (tab) {
        setCurrentTab({
          url: tab.url || "",
          title: tab.title || "",
          id: tab.id,
        });
      }
    } catch {
      // Not in extension context
    }
  };

  const refreshPageContent = useCallback(async () => {
    setIsLoading(true);
    try {
      const content = await messaging.getPageContent();
      if (content) {
        setPageContent(content);
        if (content.selectedText) {
          setSelectedText(content.selectedText);
        }
      }
    } catch {
      console.warn("Failed to get page content");
    } finally {
      setIsLoading(false);
    }
  }, []);

  const triggerSummarizeForContent = useCallback(async (content: PageContent) => {
    if (!content.content || content.content.length < 20) return;

    const url = content.url;
    if (url === lastSummarizedUrl.current) return;

    // Abort any existing stream before starting new one
    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setIsSummarizing(true);
    lastSummarizedUrl.current = url;

    const pageType = (content.metadata?.contentType as PageType) || "webpage";

    // Initialize summary with empty text and loading state
    setPageSummary({
      summary: "",
      conversation_id: "",
      page_type: pageType,
      title: content.title,
      url: content.url,
      isLoading: true,
    });

    let accumulatedSummary = "";
    let conversationId = "";

    try {
      await api.summarizePageStream(
        content.title,
        content.url,
        content.content,
        pageType,
        // onChunk: update summary incrementally as tokens arrive
        (chunk: string) => {
          accumulatedSummary += chunk;
          setPageSummary({
            summary: accumulatedSummary,
            conversation_id: conversationId,
            page_type: pageType,
            title: content.title,
            url: content.url,
            isLoading: false, // Show content as it arrives
          });
        },
        // onMeta: capture conversation metadata
        (meta: { conversation_id: string; page_type: string }) => {
          conversationId = meta.conversation_id;
          setPageSummary(prev => prev ? {
            ...prev,
            conversation_id: meta.conversation_id,
            page_type: meta.page_type as PageType,
          } : prev);
        },
        // onDone: finalize summary
        (fullResponse: string) => {
          // If this stream was aborted, don't update state
          if (controller.signal.aborted) return;
          setPageSummary({
            summary: fullResponse,
            conversation_id: conversationId,
            page_type: pageType,
            title: content.title,
            url: content.url,
            isLoading: false,
          });
        },
        // onError: handle errors
        (error: string) => {
          if (controller.signal.aborted) return;
          setPageSummary(prev => prev ? {
            ...prev,
            summary: prev.summary || "",
            isLoading: false,
            error: error,
          } : prev);
        },
        controller.signal
      );
    } catch (error) {
      // If aborted, silently skip — a new stream is already starting
      if ((error as Error)?.name === "AbortError") return;

      // Fallback: use non-streaming endpoint
      try {
        const result = await api.summarizePage(
          content.title,
          content.url,
          content.content,
          pageType
        );
        if (!controller.signal.aborted) {
          setPageSummary({
            summary: result.summary,
            conversation_id: result.conversation_id,
            page_type: result.page_type as PageType,
            title: result.title,
            url: result.url,
            isLoading: false,
          });
        }
      } catch (fallbackError) {
        if (!controller.signal.aborted) {
          setPageSummary({
            summary: "",
            conversation_id: "",
            page_type: "webpage",
            title: content.title,
            url: content.url,
            isLoading: false,
            error: (fallbackError as Error).message,
          });
        }
      }
    } finally {
      // Only clear isSummarizing if this controller is still current
      if (abortControllerRef.current === controller) {
        setIsSummarizing(false);
        abortControllerRef.current = null;

        // Process any pending content that arrived while we were summarizing
        if (pendingContentRef.current) {
          const pending = pendingContentRef.current;
          pendingContentRef.current = null;
          triggerSummarizeRef.current(pending);
        }
      }
    }
  }, []); // No dependencies — all state via refs

  // Keep the ref updated with the latest callback
  triggerSummarizeRef.current = triggerSummarizeForContent;

  const triggerSummarize = useCallback(async () => {
    if (pageContent) {
      await triggerSummarizeForContent(pageContent);
    } else {
      await refreshPageContent();
      // The PAGE_CONTENT message handler will trigger summarization
    }
  }, [pageContent, triggerSummarizeForContent, refreshPageContent]);

  const captureSelectedText = useCallback(() => {
    try {
      const selection = window.getSelection()?.toString();
      if (selection) {
        setSelectedText(selection.trim());
      }
    } catch {
      // Not in extension context
    }
  }, []);

  // Listen for text selection messages from content script
  useEffect(() => {
    const handleSelectedText = (message: any) => {
      if (message.type === "SELECTED_TEXT" && message.payload?.text) {
        setSelectedText(message.payload.text);
      }
    };

    if (chrome.runtime?.onMessage) {
      chrome.runtime.onMessage.addListener(handleSelectedText);
      return () => chrome.runtime.onMessage.removeListener(handleSelectedText);
    }
  }, []);

  return {
    currentTab,
    pageContent,
    selectedText,
    isLoading,
    pageSummary,
    isSummarizing,
    refreshPageContent,
    captureSelectedText,
    triggerSummarize,
  };
}
