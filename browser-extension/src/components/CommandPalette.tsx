/* ── Command Palette (CMD+K) ──
   Universal AI command palette inspired by Raycast, Linear, and Cursor.
   Triggered via CMD+K. Supports fuzzy search of actions.
*/
import React, { useState, useEffect, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";

interface Command {
  id: string;
  icon: string;
  label: string;
  description?: string;
  category: "ai" | "tools" | "navigation" | "memory" | "workflow";
  action: () => void;
  shortcut?: string;
}

interface CommandPaletteProps {
  isOpen: boolean;
  onClose: () => void;
  onSendMessage: (message: string) => void;
}

export const CommandPalette: React.FC<CommandPaletteProps> = ({
  isOpen,
  onClose,
  onSendMessage,
}) => {
  const [query, setQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLDivElement>(null);

  // Reset state when opened
  useEffect(() => {
    if (isOpen) {
      setQuery("");
      setSelectedIndex(0);
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [isOpen]);

  // ── Commands ──
  const commands: Command[] = [
    // AI Actions
    { id: "ask", icon: "💬", label: "Ask anything...", description: "Send a message to Jarvis AI", category: "ai", action: () => {} },
    { id: "summarize", icon: "📄", label: "Summarize this page", description: "AI summary of current page", category: "ai", action: () => onSendMessage("Summarize this page") },
    { id: "explain", icon: "💡", label: "Explain this page", description: "Simple explanation of content", category: "ai", action: () => onSendMessage("Explain this page in simple terms") },
    { id: "keypoints", icon: "📝", label: "Extract key points", description: "Key takeaways and action items", category: "ai", action: () => onSendMessage("Extract the key points and action items from this page") },

    // Research
    { id: "research", icon: "🔍", label: "Research topic", description: "Deep dive research on any topic", category: "workflow", action: () => onSendMessage("Research the topic of this page") },
    { id: "compare", icon: "⚖️", label: "Compare & analyze", description: "Compare multiple sources", category: "workflow", action: () => onSendMessage("Compare and analyze the key information here") },

    // Tools
    { id: "notes", icon: "📝", label: "Create a note", description: "Save a note from this page", category: "tools", action: () => onSendMessage("Create a note from this page") },
    { id: "flashcards", icon: "🃏", label: "Generate flashcards", description: "Create study flashcards", category: "tools", action: () => onSendMessage("Generate flashcards from this content") },
    { id: "questions", icon: "❓", label: "Generate questions", description: "Create practice questions", category: "tools", action: () => onSendMessage("Generate practice questions from this content") },

    // Memory
    { id: "history", icon: "🕐", label: "Search conversation history", description: "Find previous conversations", category: "memory", action: () => {} },
    { id: "related", icon: "🔗", label: "Find related content", description: "Discover related resources", category: "memory", action: () => onSendMessage("Find related resources and content") },
  ];

  // ── Filtering ──
  const filteredCommands = commands.filter((cmd) => {
    if (!query.trim()) return true;
    const q = query.toLowerCase();
    return (
      cmd.label.toLowerCase().includes(q) ||
      cmd.description?.toLowerCase().includes(q) ||
      cmd.category.toLowerCase().includes(q)
    );
  });

  // ── Categories ──
  const categories = [...new Set(filteredCommands.map((c) => c.category))];
  const categoryLabels: Record<string, string> = {
    ai: "AI Actions",
    tools: "Tools",
    navigation: "Navigation",
    memory: "Memory & History",
    workflow: "Workflows",
  };
  const categoryIcons: Record<string, string> = {
    ai: "🤖",
    tools: "🔧",
    navigation: "🧭",
    memory: "🧠",
    workflow: "⚡",
  };

  // ── Keyboard Navigation ──
  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === "Escape") {
        onClose();
        return;
      }
      if (e.key === "ArrowDown") {
        e.preventDefault();
        setSelectedIndex((prev) =>
          prev < filteredCommands.length - 1 ? prev + 1 : 0
        );
      }
      if (e.key === "ArrowUp") {
        e.preventDefault();
        setSelectedIndex((prev) =>
          prev > 0 ? prev - 1 : filteredCommands.length - 1
        );
      }
      if (e.key === "Enter" && filteredCommands.length > 0) {
        e.preventDefault();
        const cmd = filteredCommands[selectedIndex];
        if (cmd) {
          cmd.action();
          onClose();
        }
      }
    },
    [filteredCommands, selectedIndex, onClose]
  );

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          className="command-overlay"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.1 }}
          onClick={onClose}
        >
          <motion.div
            className="command-palette"
            initial={{ opacity: 0, scale: 0.95, y: -20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: -20 }}
            transition={{ duration: 0.15, ease: "easeOut" }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Search Input */}
            <div className="flex items-center gap-3 px-4 py-3 border-b border-jarvis-border">
              <svg className="w-5 h-5 text-gray-400 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setSelectedIndex(0);
                }}
                onKeyDown={handleKeyDown}
                placeholder="Ask Jarvis AI or search commands..."
                className="flex-1 bg-transparent border-none outline-none text-sm text-white placeholder-gray-500"
                autoFocus
              />
              <kbd className="hidden sm:inline-flex items-center px-2 py-1 rounded-md text-[10px] font-medium bg-surface-lighter text-gray-500 border border-jarvis-border">
                ESC
              </kbd>
            </div>

            {/* Results */}
            <div
              ref={listRef}
              className="flex-1 overflow-y-auto p-2 max-h-[400px]"
            >
              {filteredCommands.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-8 text-center">
                  <div className="w-10 h-10 rounded-xl bg-surface-lighter flex items-center justify-center mb-3">
                    <span className="text-lg">🔍</span>
                  </div>
                  <p className="text-sm text-gray-400">No results found</p>
                  <p className="text-xs text-gray-500 mt-1">Try a different search term</p>
                </div>
              ) : (
                categories.map((cat) => (
                  <div key={cat} className="mb-2 last:mb-0">
                    <div className="flex items-center gap-1.5 px-2 py-1.5">
                      <span className="text-xs">{categoryIcons[cat]}</span>
                      <span className="text-[10px] font-semibold text-gray-500 uppercase tracking-wider">
                        {categoryLabels[cat] || cat}
                      </span>
                    </div>
                    {filteredCommands
                      .filter((c) => c.category === cat)
                      .map((cmd, idx) => {
                        const globalIndex = filteredCommands.indexOf(cmd);
                        return (
                          <button
                            key={cmd.id}
                            onClick={() => {
                              cmd.action();
                              onClose();
                            }}
                            onMouseEnter={() => setSelectedIndex(globalIndex)}
                            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-all duration-150 ${
                              globalIndex === selectedIndex
                                ? "bg-jarvis-500/15 border border-jarvis-500/20"
                                : "border border-transparent hover:bg-glass-white-hover"
                            }`}
                          >
                            <span className="text-base flex-shrink-0">{cmd.icon}</span>
                            <div className="flex-1 min-w-0">
                              <p className="text-sm font-medium text-gray-200 truncate">
                                {cmd.label}
                              </p>
                              {cmd.description && (
                                <p className="text-xs text-gray-500 truncate">
                                  {cmd.description}
                                </p>
                              )}
                            </div>
                            {cmd.shortcut && (
                              <kbd className="flex-shrink-0 px-1.5 py-0.5 rounded text-[10px] font-mono bg-surface-lighter text-gray-500 border border-jarvis-border">
                                {cmd.shortcut}
                              </kbd>
                            )}
                          </button>
                        );
                      })}
                  </div>
                ))
              )}
            </div>

            {/* Footer */}
            <div className="flex items-center gap-3 px-4 py-2.5 border-t border-jarvis-border bg-surface/50">
              <div className="flex items-center gap-3 text-[10px] text-gray-500">
                <span className="flex items-center gap-1">
                  <kbd className="px-1 py-0.5 rounded bg-surface-lighter border border-jarvis-border font-mono">↑↓</kbd>
                  Navigate
                </span>
                <span className="flex items-center gap-1">
                  <kbd className="px-1 py-0.5 rounded bg-surface-lighter border border-jarvis-border font-mono">↵</kbd>
                  Select
                </span>
                <span className="flex items-center gap-1">
                  <kbd className="px-1 py-0.5 rounded bg-surface-lighter border border-jarvis-border font-mono">ESC</kbd>
                  Close
                </span>
              </div>
              {query && (
                <span className="ml-auto text-[10px] text-gray-500">
                  {filteredCommands.length} result{filteredCommands.length !== 1 ? "s" : ""}
                </span>
              )}
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default CommandPalette;
