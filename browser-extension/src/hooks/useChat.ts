/* ── Chat Hook for AI Conversations (Autonomous Mode) ── */
import { useState, useCallback } from "react";
import { ChatMessage, ChatMode, Conversation, PageContent, DetectedIntent, AutonomousResponse } from "../types";
import api from "../services/api";
import messaging from "../services/messaging";
import storage from "../services/storage";

interface UseChatReturn {
  messages: ChatMessage[];
  isStreaming: boolean;
  currentConversation: Conversation | null;
  conversations: Conversation[];
  currentIntent: DetectedIntent | null;
  currentAgent: string | null;
  currentWorkflow: string | null;
  sendMessage: (content: string, mode?: ChatMode) => Promise<void>;
  loadConversation: (id: string) => Promise<void>;
  loadConversations: () => Promise<void>;
  createNewConversation: () => void;
  deleteConversation: (id: string) => Promise<void>;
  clearMessages: () => void;
}

export function useChat(): UseChatReturn {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentIntent, setCurrentIntent] = useState<DetectedIntent | null>(null);
  const [currentAgent, setCurrentAgent] = useState<string | null>(null);
  const [currentWorkflow, setCurrentWorkflow] = useState<string | null>(null);
  const generateId = () => crypto.randomUUID();

  const sendMessage = useCallback(async (content: string, mode?: ChatMode) => {
    if (!content.trim() || isStreaming) return;

    setIsStreaming(true);
    setCurrentIntent(null);

    // Add user message
    const userMessage: ChatMessage = {
      id: generateId(),
      role: "user",
      content,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);

    // Add placeholder for assistant
    const assistantMessage: ChatMessage = {
      id: generateId(),
      role: "assistant",
      content: "",
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, assistantMessage]);

    try {
      // Get page context if available
      let pageContent: PageContent | null = null;
      try {
        pageContent = await messaging.getPageContent();
      } catch {
        // Not in extension context
      }

      // Send to backend API — mode is now optional, auto-detected
      const response = await api.sendMessage(
        content,
        currentConversation?.id,
        mode,  // Can be undefined — backend will auto-detect
        {
          page_content: pageContent?.content,
          url: pageContent?.url,
          selected_text: pageContent?.selectedText,
          page_title: pageContent?.title,
          page_type: pageContent?.metadata?.contentType,
        }
      );

      // Extract intent info from response
      if (response.detected_intent) {
        setCurrentIntent(response.detected_intent);
      }
      if (response.detected_agent) {
        setCurrentAgent(response.detected_agent);
      }
      if (response.detected_workflow) {
        setCurrentWorkflow(response.detected_workflow);
      }

      // Update assistant message with response
      const updatedMessage: ChatMessage = {
        ...assistantMessage,
        content: response.response,
      };

      setMessages((prev) =>
        prev.map((m) => (m.id === assistantMessage.id ? updatedMessage : m))
      );

      // Update conversation
      if (!currentConversation) {
        const newConversation: Conversation = {
          id: response.conversation_id,
          title: content.substring(0, 50),
          mode: (response.detected_agent as ChatMode) || "chat",
          messages: [],
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString(),
        };
        setCurrentConversation(newConversation);
        await storage.addConversation(newConversation);
      }
    } catch (error) {
      // Update with error message
      const errorMessage: ChatMessage = {
        ...assistantMessage,
        content: `Error: ${(error as Error).message}. Please check your connection and try again.`,
      };

      setMessages((prev) =>
        prev.map((m) => (m.id === assistantMessage.id ? errorMessage : m))
      );
    } finally {
      setIsStreaming(false);
    }
  }, [isStreaming, currentConversation]);

  const loadConversation = useCallback(async (id: string) => {
    try {
      const conversation = await api.getConversation(id);
      setCurrentConversation(conversation);
      setMessages(conversation.messages || []);
    } catch {
      // Try loading from local storage
      const stored = await storage.getConversations();
      const conv = stored.find((c) => c.id === id);
      if (conv) {
        setCurrentConversation(conv);
        setMessages(conv.messages);
      }
    }
  }, []);

  const loadConversations = useCallback(async () => {
    try {
      const result = await api.getConversations();
      setConversations(result.conversations);
    } catch {
      // Fallback to local storage
      const stored = await storage.getConversations();
      setConversations(stored);
    }
  }, []);

  const createNewConversation = useCallback(() => {
    setCurrentConversation(null);
    setMessages([]);
    setCurrentIntent(null);
    setCurrentAgent(null);
    setCurrentWorkflow(null);
  }, []);

  const deleteConversation = useCallback(async (id: string) => {
    try {
      await api.deleteConversation(id);
    } catch {
      // Also delete from local storage
    }
    await storage.deleteConversation(id);
    setConversations((prev) => prev.filter((c) => c.id !== id));
    if (currentConversation?.id === id) {
      createNewConversation();
    }
  }, [currentConversation, createNewConversation]);

  const clearMessages = useCallback(() => {
    setMessages([]);
    setCurrentConversation(null);
    setCurrentIntent(null);
    setCurrentAgent(null);
    setCurrentWorkflow(null);
  }, []);

  return {
    messages,
    isStreaming,
    currentConversation,
    conversations,
    currentIntent,
    currentAgent,
    currentWorkflow,
    sendMessage,
    loadConversation,
    loadConversations,
    createNewConversation,
    deleteConversation,
    clearMessages,
  };
}
