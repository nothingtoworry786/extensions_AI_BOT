/* ── Main Sidebar Component (Autonomous AI Operating System) ──
   Complete futuristic redesign: glassmorphism, command palette, AI thinking,
   dynamic context panels, voice-ready, intelligent auto-adaptation.
*/
import React, { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChatMessage, PageContent, PageSummary, INTENT_DISPLAY } from "../types";
import { useChat } from "../hooks/useChat";
import { useTab } from "../hooks/useTab";
import { ChatMessage as ChatMessageComponent } from "./ChatMessage";
import { AIThinkingIndicator, type ThinkingState } from "./AIThinkingIndicator";
import { CommandPalette } from "./CommandPalette";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { NotesPanel } from "./NotesPanel";
import { SettingsPanel } from "./SettingsPanel";
import { ToolManager } from "./ToolManager";

type Panel = "chat" | "notes" | "tools" | "settings";

interface SidebarProps {
  onClose?: () => void;
}

/* ── Auto-summary threshold: only summarize pages with enough content ── */

export const Sidebar: React.FC<SidebarProps> = ({ onClose }) => {
  const {
    messages,
    isStreaming,
    currentIntent,
    currentAgent,
    currentWorkflow,
    sendMessage,
    clearMessages,
  } = useChat();

  const {
    currentTab,
    pageContent,
    selectedText,
    pageSummary,
    isSummarizing,
    triggerSummarize,
  } = useTab();

  const [activePanel, setActivePanel] = useState<Panel>("chat");
  const [inputValue, setInputValue] = useState("");

  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // ── CMD+K Listener ──
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        setCommandPaletteOpen(true);
      }
      if (e.key === "Escape") {
        setCommandPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  // ── Auto-scroll ──
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isStreaming]);

  // ── Auto-show summary card when available ──
  const showSummary = pageSummary || isSummarizing;

  // ── Intent display ──
  const intentConfig = currentIntent?.intent
    ? INTENT_DISPLAY[currentIntent.intent] || INTENT_DISPLAY.general_chat
    : null;

  // ── Thinking state from AI activity ──
  const thinkingState: ThinkingState = isStreaming
    ? currentIntent?.intent === "research"
      ? "searching"
      : currentIntent?.intent === "coding" || currentIntent?.intent === "analyze_code"
      ? "analyzing"
      : currentIntent?.intent === "compare"
      ? "comparing"
      : currentIntent?.intent === "transcript_analysis"
      ? "reading"
      : currentIntent?.intent === "summarize"
      ? "analyzing"
      : "generating"
    : "idle";

  // ── Send message handler ──
  const handleSendMessage = async () => {
    if (!inputValue.trim() || isStreaming) return;
    const message = inputValue.trim();
    setInputValue("");
    await sendMessage(message);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // ── Panels ──
  const panels: { id: Panel; label: string; icon: string }[] = [
    { id: "chat", label: "Chat", icon: "💬" },
    { id: "notes", label: "Notes", icon: "📝" },
    { id: "tools", label: "Tools", icon: "🔧" },
    { id: "settings", label: "Settings", icon: "⚙️" },
  ];

  // ── Placeholder ──
  const getPlaceholder = () => {
    if (isStreaming) return "Waiting for response...";
    if (selectedText) return "Ask about selected text...";
    if (currentTab?.url?.includes("github.com")) return "Ask about this repository...";
    if (currentTab?.url?.includes("youtube.com") || currentTab?.url?.includes("youtu.be"))
      return "Ask about this video...";
    return "Ask Jarvis AI anything...";
  };

  // ── Page type detection ──
  const pageType = (() => {
    const url = currentTab?.url || "";
    if (url.includes("github.com")) return "github" as const;
    if (url.includes("youtube.com") || url.includes("youtu.be")) return "video" as const;
    if (url.endsWith(".pdf")) return "pdf" as const;
    return "webpage" as const;
  })();

  /* =============================================
     RENDER
  ============================================= */
  return (
    <div className="flex flex-col h-full bg-surface-dark noise-bg">
      {/* ── Command Palette ── */}
      <CommandPalette
        isOpen={commandPaletteOpen}
        onClose={() => setCommandPaletteOpen(false)}
        onSendMessage={(msg) => {
          sendMessage(msg);
        }}
      />

      {/* ── Header ── */}
      <div className="relative flex items-center justify-between px-4 py-3 border-b border-jarvis-border bg-surface/30 backdrop-blur-md">
        {/* Background glow */}
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute top-0 right-0 w-32 h-32 bg-jarvis-500/5 rounded-full blur-3xl" />
        </div>

        <div className="flex items-center gap-2.5 relative z-10">
          <div className="relative">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-jarvis-500 to-cyan-500 flex items-center justify-center">
              <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <div className="absolute -top-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-emerald-500 border-2 border-surface-dark">
              <div className="absolute inset-0 rounded-full bg-emerald-500 animate-ping opacity-50" />
            </div>
          </div>
          <div>
            <h1 className="text-sm font-semibold text-white">Jarvis AI</h1>
            <p className="text-[10px] text-gray-500">Intelligent Copilot</p>
          </div>
        </div>

        <div className="flex items-center gap-1.5 relative z-10">
          {/* Command palette hint */}
          <button
            onClick={() => setCommandPaletteOpen(true)}
            className="hidden sm:flex items-center gap-1.5 px-2 py-1 rounded-md bg-glass-white border border-jarvis-border hover:bg-glass-white-hover transition-all text-[10px] text-gray-500"
          >
            <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 10h16M4 14h16M4 18h16" />
            </svg>
            <kbd className="font-mono text-[9px] opacity-60">⌘K</kbd>
          </button>

          {currentTab && (
            <div className="hidden lg:flex items-center gap-1.5 text-[10px] text-gray-500 max-w-[120px] truncate">
              <div className={`w-2 h-2 rounded-full ${
                pageType === "github" ? "bg-purple-500/60" :
                pageType === "video" ? "bg-red-500/60" :
                "bg-cyan-500/60"
              }`} />
              <span className="truncate">{currentTab.title}</span>
            </div>
          )}

          {onClose && (
            <button onClick={onClose} className="btn-icon w-7 h-7">
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          )}
        </div>
      </div>

      {/* ── AI Thinking Bar ── */}
      <AnimatePresence>
        {isStreaming && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-b border-jarvis-border/50 overflow-hidden"
          >
            <div className="px-3 py-2 bg-jarvis-500/[0.02]">
              <AIThinkingIndicator
                state={thinkingState}
                agent={currentAgent}
                workflow={currentWorkflow}
                size="sm"
              />
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* ── Navigation Bar ── */}
      <div className="flex items-center gap-0.5 px-3 py-2 border-b border-jarvis-border bg-surface/20 overflow-x-auto scrollbar-hide">
        {panels.map(({ id, label, icon }) => (
          <button
            key={id}
            onClick={() => setActivePanel(id)}
            className={`
              flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap
              transition-all duration-200
              ${activePanel === id
                ? "bg-jarvis-500/15 text-jarvis-400 shadow-sm border border-jarvis-500/20"
                : "text-gray-500 hover:text-gray-300 hover:bg-glass-white border border-transparent"
              }
            `}
          >
            <span>{icon}</span>
            <span>{label}</span>
          </button>
        ))}

        {/* Spacer */}
        <div className="flex-1" />

        {/* Clear chat */}
        {activePanel === "chat" && messages.length > 0 && (
          <button
            onClick={clearMessages}
            className="text-[10px] text-gray-600 hover:text-gray-400 transition-colors px-2 py-1"
          >
            Clear
          </button>
        )}
      </div>

      {/* ── Panel Content ── */}
      <div className="flex-1 overflow-hidden">
        {activePanel === "chat" && (
          <div className="flex flex-col h-full">
            {/* ── Auto-Summary Card ── */}
            <AnimatePresence>
              {showSummary && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: "auto", opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  className="border-b border-jarvis-border/50 overflow-hidden"
                >
                  <PageSummaryCard
                    summary={pageSummary}
                    isSummarizing={isSummarizing}
                    pageContent={pageContent}
                    currentTab={currentTab}
                    onRetry={triggerSummarize}
                    onSendMessage={sendMessage}
                  />
                </motion.div>
              )}
            </AnimatePresence>

            {/* Summarize trigger button */}
            {!showSummary && currentTab && !isSummarizing && (
              <div className="px-3 pt-3 pb-1">
                <motion.button
                  whileHover={{ scale: 1.01 }}
                  whileTap={{ scale: 0.99 }}
                  onClick={triggerSummarize}
                  className="w-full flex items-center gap-2 px-3 py-2.5 rounded-xl glass-card hover:glass-card-hover transition-all text-xs text-jarvis-400 group"
                >
                  <svg className="w-4 h-4 transition-transform group-hover:rotate-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                  <span className="font-medium">Summarize this page with AI</span>
                  <svg className="w-3.5 h-3.5 ml-auto text-gray-600 group-hover:text-jarvis-400 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </motion.button>
              </div>
            )}

            {/* ── Messages Area ── */}
            <div className="flex-1 overflow-y-auto px-3 py-3 space-y-3 scrollbar-thin">
              <AnimatePresence mode="popLayout">
                {messages.length === 0 ? (
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="flex flex-col items-center justify-center h-full text-center px-4"
                  >
                    {/* Ambient glow */}
                    <div className="relative mb-6">
                      <div className="absolute inset-0 bg-jarvis-500/10 rounded-full blur-3xl scale-150" />
                      <div className="relative w-20 h-20 rounded-2xl bg-gradient-to-br from-jarvis-500/20 via-jarvis-500/10 to-cyan-500/20 border border-jarvis-border flex items-center justify-center">
                        <div className="ai-orb w-10 h-10" />
                      </div>
                    </div>

                    <h3 className="text-base font-semibold text-white mb-1">
                      How can I help you?
                    </h3>
                    <p className="text-xs text-gray-500 max-w-[260px] mb-6 leading-relaxed">
                      I automatically understand what you need — just ask naturally.
                      Try <kbd className="px-1 py-0.5 rounded bg-surface-lighter border border-jarvis-border font-mono text-[10px]">⌘K</kbd> for commands.
                    </p>

                    {/* Quick Actions */}
                    <div className="space-y-2 w-full max-w-[280px]">
                      <QuickAction icon="📄" label="Summarize this page" onClick={() => sendMessage("Summarize this page")} />
                      <QuickAction icon="🔍" label="What's this page about?" onClick={() => sendMessage("What's this page about?")} />
                      <QuickAction icon="💡" label="Explain selected text" onClick={() => sendMessage(`Explain this: ${selectedText || "no text selected"}`)} />
                    </div>

                    {/* Context-aware */}
                    {pageType === "github" && (
                      <div className="mt-3 space-y-2 w-full max-w-[280px]">
                        <QuickAction icon="💻" label="Explain this repository" onClick={() => sendMessage("Explain this GitHub repository")} />
                        <QuickAction icon="🐛" label="Find potential bugs" onClick={() => sendMessage("Find potential bugs or issues in this code")} />
                      </div>
                    )}
                    {pageType === "video" && (
                      <div className="mt-3 space-y-2 w-full max-w-[280px]">
                        <QuickAction icon="🎬" label="Summarize this video" onClick={() => sendMessage("Summarize this video")} />
                        <QuickAction icon="📝" label="Get key points" onClick={() => sendMessage("What are the key points from this video?")} />
                      </div>
                    )}
                  </motion.div>
                ) : (
                  messages.map((msg, idx) => (
                    <motion.div
                      key={msg.id}
                      layout
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.2, delay: Math.min(idx * 0.02, 0.3) }}
                    >
                      <ChatMessageComponent
                        message={msg}
                        isStreaming={isStreaming && idx === messages.length - 1 && msg.role === "assistant"}
                      />
                    </motion.div>
                  ))
                )}
              </AnimatePresence>

              {/* Intent indicator during streaming (compact) */}
              {isStreaming && intentConfig && messages[messages.length - 1]?.content !== "" && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="flex items-center gap-2 px-2 py-1"
                >
                  <span className="text-xs">{intentConfig.icon}</span>
                  <span className={`text-[10px] font-medium ${intentConfig.color}`}>
                    {intentConfig.label}...
                  </span>
                  <div className="flex gap-0.5">
                    <motion.span
                      className="w-1 h-1 rounded-full bg-jarvis-400"
                      animate={{ y: [0, -3, 0], opacity: [0.4, 1, 0.4] }}
                      transition={{ duration: 1.2, repeat: Infinity, delay: 0 }}
                    />
                    <motion.span
                      className="w-1 h-1 rounded-full bg-jarvis-400"
                      animate={{ y: [0, -3, 0], opacity: [0.4, 1, 0.4] }}
                      transition={{ duration: 1.2, repeat: Infinity, delay: 0.2 }}
                    />
                    <motion.span
                      className="w-1 h-1 rounded-full bg-jarvis-400"
                      animate={{ y: [0, -3, 0], opacity: [0.4, 1, 0.4] }}
                      transition={{ duration: 1.2, repeat: Infinity, delay: 0.4 }}
                    />
                  </div>
                </motion.div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* ── Input Area ── */}
            <div className="px-3 py-3 border-t border-jarvis-border bg-surface/30 backdrop-blur-sm">
              {/* Selected text indicator */}
              <AnimatePresence>
                {selectedText && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="mb-2 overflow-hidden"
                  >
                    <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-jarvis-500/10 border border-jarvis-500/20">
                      <span className="text-xs text-jarvis-400 font-medium">📎</span>
                      <span className="text-xs text-gray-500 truncate flex-1">{selectedText.substring(0, 60)}...</span>
                      <motion.button
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={() => sendMessage(`About this: ${selectedText}`)}
                        className="text-[10px] text-jarvis-400 hover:text-jarvis-300 font-medium px-2 py-0.5 rounded bg-jarvis-500/10 hover:bg-jarvis-500/20 transition-colors"
                      >
                        Ask
                      </motion.button>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

              <div className="flex items-end gap-2">
                <div className="flex-1 relative">
                  <textarea
                    ref={inputRef}
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder={getPlaceholder()}
                    disabled={isStreaming}
                    rows={2}
                    className="glass-input resize-none pr-12 text-sm min-h-[44px] max-h-[120px]"
                    style={{ scrollbarWidth: "thin" }}
                  />

                  {/* Context icon */}
                  <div className="absolute bottom-2.5 left-3 pointer-events-none opacity-40">
                    {pageType === "github" && !inputValue && <span className="text-xs">💻</span>}
                    {pageType === "video" && !inputValue && <span className="text-xs">🎬</span>}
                  </div>

                  {/* Voice button placeholder */}
                  {!inputValue && !isStreaming && (
                    <button
                      className="absolute bottom-2.5 right-3 text-gray-600 hover:text-gray-400 transition-colors"
                      title="Voice input (coming soon)"
                    >
                      <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
                      </svg>
                    </button>
                  )}
                </div>

                <motion.button
                  whileHover={inputValue.trim() && !isStreaming ? { scale: 1.05 } : {}}
                  whileTap={inputValue.trim() && !isStreaming ? { scale: 0.95 } : {}}
                  onClick={handleSendMessage}
                  disabled={!inputValue.trim() || isStreaming}
                  className={`
                    p-3 rounded-xl transition-all duration-200 flex-shrink-0
                    ${inputValue.trim() && !isStreaming
                      ? "bg-gradient-to-br from-jarvis-500 to-purple-600 text-white shadow-lg shadow-jarvis-500/25 glow"
                      : "bg-glass-white border border-jarvis-border text-gray-500 cursor-not-allowed"
                    }
                  `}
                >
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19V5m0 0l-7 7m7-7l7 7" />
                  </svg>
                </motion.button>
              </div>

              {/* Bottom hint */}
              <div className="flex items-center justify-between mt-1.5 px-0.5">
                <span className="text-[9px] text-gray-600">
                  Jarvis AI · Autonomous Copilot
                </span>
                <span className="text-[9px] text-gray-600">
                  <kbd className="font-mono">⌘K</kbd> Commands
                </span>
              </div>
            </div>
          </div>
        )}

        {/* ── Other panels ── */}
        <AnimatePresence mode="wait">
          {activePanel !== "chat" && (
            <motion.div
              key={activePanel}
              initial={{ opacity: 0, x: 10 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -10 }}
              transition={{ duration: 0.15 }}
              className="h-full"
            >
              {activePanel === "notes" && <NotesPanel />}
              {activePanel === "tools" && <ToolManager />}
              {activePanel === "settings" && <SettingsPanel />}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

/* ═══════════════════════════════════════════════════
   Page Summary Card
   ═══════════════════════════════════════════════════ */
const PAGE_TYPE_CONFIG: Record<string, { icon: string; label: string; color: string }> = {
  article: { icon: "📄", label: "Article", color: "text-blue-400 bg-blue-500/10 border-blue-500/20" },
  documentation: { icon: "📚", label: "Documentation", color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" },
  github: { icon: "💻", label: "GitHub", color: "text-purple-400 bg-purple-500/10 border-purple-500/20" },
  video: { icon: "🎬", label: "Video", color: "text-red-400 bg-red-500/10 border-red-500/20" },
  pdf: { icon: "📕", label: "PDF", color: "text-orange-400 bg-orange-500/10 border-orange-500/20" },
  webpage: { icon: "🌐", label: "Webpage", color: "text-gray-400 bg-gray-500/10 border-gray-500/20" },
};

const PageSummaryCard: React.FC<{
  summary: PageSummary | null;
  isSummarizing: boolean;
  pageContent: PageContent | null;
  currentTab: { url: string; title: string; id?: number } | null;
  onRetry: () => void;
  onSendMessage: (message: string) => void;
}> = ({ summary, isSummarizing, pageContent, currentTab, onRetry, onSendMessage }) => {
  const pageType = summary?.page_type || pageContent?.metadata?.contentType || "webpage";
  const typeConfig = PAGE_TYPE_CONFIG[pageType] || PAGE_TYPE_CONFIG.webpage;

  // Loading state
  if (isSummarizing || (summary?.isLoading && !summary?.summary)) {
    return (
      <div className="px-3 pt-3 pb-2">
        <div className="glass-card rounded-xl p-3">
          <div className="flex items-center gap-2 mb-2">
            <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium ${
              typeConfig.color
            }`}>
              {typeConfig.icon} {typeConfig.label}
            </span>
            <span className="text-[10px] text-gray-500 animate-pulse-soft">Analyzing...</span>
          </div>
          <div className="space-y-2">
            <div className="h-2.5 bg-glass-white rounded animate-pulse w-3/4" />
            <div className="h-2.5 bg-glass-white rounded animate-pulse w-full" />
            <div className="h-2.5 bg-glass-white rounded animate-pulse w-5/6" />
            <div className="h-2.5 bg-glass-white rounded animate-pulse w-2/3" />
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (summary?.error) {
    return (
      <div className="px-3 pt-3 pb-2">
        <div className="rounded-xl bg-red-500/5 border border-red-500/20 p-3">
          <div className="flex items-center justify-between mb-1">
            <div className="flex items-center gap-2">
              <span className="text-sm">⚠️</span>
              <span className="text-xs font-medium text-red-400">Summary failed</span>
            </div>
            <button onClick={onRetry} className="text-[10px] text-jarvis-400 hover:text-jarvis-300">Retry</button>
          </div>
          <p className="text-[10px] text-gray-500">{summary.error}</p>
        </div>
      </div>
    );
  }

  // Summary ready
  if (summary?.summary) {
    return (
      <div className="px-3 pt-3 pb-2">
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          className={`glass-card rounded-xl overflow-hidden ${
            isSummarizing ? "stream-glow stream-highlight" : ""
          }`}
        >
          {/* Header */}
          <div className="flex items-center gap-2 px-3 py-2 bg-glass-white border-b border-jarvis-border/40">
            <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full text-[10px] font-medium ${
              typeConfig.color
            }`}>
              {typeConfig.icon} {typeConfig.label}
            </span>
            <span className="flex-1 text-[10px] text-gray-500 truncate" title={currentTab?.title}>
              {currentTab?.title || summary.title}
            </span>
            <motion.button
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
              onClick={onRetry}
              className="text-gray-500 hover:text-jarvis-400 transition-colors"
              title="Refresh summary"
            >
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            </motion.button>
          </div>

          {/* Summary Content */}
          <div className={`px-3 py-2 max-h-[200px] overflow-y-auto text-xs text-gray-300 leading-relaxed prose prose-invert prose-xs scrollbar-thin ${
            isSummarizing ? "cursor-blink" : ""
          }`}>
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                p: ({ children }: any) => <p className="mb-1.5 last:mb-0">{children}</p>,
                ul: ({ children }: any) => <ul className="space-y-0.5 my-1">{children}</ul>,
                li: ({ children }: any) => <li className="text-gray-300">{children}</li>,
                strong: ({ children }: any) => <strong className="text-gray-200 font-semibold">{children}</strong>,
                a: ({ href, children }: any) => (
                  <a href={href} target="_blank" rel="noopener noreferrer" className="text-jarvis-400 hover:text-jarvis-300 underline">{children}</a>
                ),
                h1: ({ children }: any) => <h1 className="text-sm font-bold text-white mt-2 mb-1">{children}</h1>,
                h2: ({ children }: any) => <h2 className="text-xs font-bold text-white mt-2 mb-1">{children}</h2>,
                h3: ({ children }: any) => <h3 className="text-xs font-semibold text-gray-200 mt-1.5 mb-0.5">{children}</h3>,
                code: ({ className, children, ...props }: any) => {
                  const isInline = !className;
                  return isInline ? (
                    <code className="bg-glass-white px-1 py-0.5 rounded text-[10px] font-mono text-jarvis-300" {...props}>{children}</code>
                  ) : (
                    <pre className="bg-surface-dark/80 border border-jarvis-border rounded-lg p-2 my-1 overflow-x-auto">
                      <code className="text-[10px] font-mono text-gray-300" {...props}>{children}</code>
                    </pre>
                  );
                },
              }}
            >
              {summary.summary}
            </ReactMarkdown>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-1 px-3 py-2 bg-glass-white border-t border-jarvis-border/40">
            <SummaryAction icon="🔍" label="Research" onClick={() => onSendMessage(`Research the topic of this page: ${summary.title}`)} />
            <SummaryAction icon="💡" label="Explain" onClick={() => onSendMessage("Explain this page in simple terms")} />
            <SummaryAction icon="📝" label="Key Points" onClick={() => onSendMessage("Extract the key points and action items from this page")} />
            <SummaryAction icon="❓" label="Ask" onClick={() => onSendMessage(`I have a question about this page: ${summary.title}`)} />
          </div>
        </motion.div>
      </div>
    );
  }

  return null;
};

/* ── Summary Action Button ── */
const SummaryAction: React.FC<{
  icon: string;
  label: string;
  onClick: () => void;
}> = ({ icon, label, onClick }) => (
  <motion.button
    whileHover={{ scale: 1.02 }}
    whileTap={{ scale: 0.98 }}
    onClick={onClick}
    className="flex-1 flex items-center justify-center gap-1 px-1.5 py-1 rounded-md text-[10px] font-medium text-gray-500 hover:text-white hover:bg-glass-white-hover border border-transparent hover:border-jarvis-border transition-all"
  >
    <span>{icon}</span>
    <span className="hidden sm:inline">{label}</span>
  </motion.button>
);

/* ── Quick Action Component ── */
const QuickAction: React.FC<{
  icon: string;
  label: string;
  onClick: () => void;
}> = ({ icon, label, onClick }) => (
  <motion.button
    whileHover={{ scale: 1.02, x: 2 }}
    whileTap={{ scale: 0.98 }}
    onClick={onClick}
    className="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl glass-card hover:glass-card-hover transition-all text-left group"
  >
    <span className="text-lg">{icon}</span>
    <span className="text-xs text-gray-300 group-hover:text-white transition-colors flex-1">{label}</span>
    <svg className="w-3.5 h-3.5 text-gray-600 group-hover:text-jarvis-400 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
    </svg>
  </motion.button>
);

export default Sidebar;
