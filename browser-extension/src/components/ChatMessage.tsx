/* ── Chat Message Component ──
   Futuristic glassmorphism design with streaming animations, animated code blocks,
   and premium visual effects.
*/
import React, { useState } from "react";
import { motion } from "framer-motion";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { ChatMessage as ChatMessageType } from "../types";

interface ChatMessageProps {
  message: ChatMessageType;
  isStreaming?: boolean;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message, isStreaming }) => {
  const isUser = message.role === "user";
  const isAssistant = message.role === "assistant";

  return (
    <motion.div
      initial={{ opacity: 0, y: 12, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.25, ease: [0.34, 1.56, 0.64, 1] }}
      className={`flex ${isUser ? "justify-end" : "justify-start"}`}
    >
      <div
        className={`max-w-[88%] ${
          isUser
            ? "message-bubble-user"
            : "message-bubble-assistant"
        } ${isStreaming ? "stream-glow stream-highlight" : ""}`}
      >
        {/* Assistant header */}
        {isAssistant && (
          <div className="flex items-center gap-2 mb-2">
            <div className="relative">
              <div className="w-6 h-6 rounded-full bg-gradient-to-br from-jarvis-400 to-cyan-400 flex items-center justify-center">
                <svg className="w-3.5 h-3.5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              {isStreaming && (
                <div className="absolute -inset-1 rounded-full bg-jarvis-400/20 animate-pulse" />
              )}
            </div>
            <span className="text-xs font-medium text-jarvis-400">Jarvis AI</span>
            {isStreaming && (
              <div className="flex gap-0.5 ml-1">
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
            )}
          </div>
        )}

        {/* Message content */}
        <div className={`prose prose-invert max-w-none text-sm ${isUser ? "text-white/95" : "text-gray-200"}`}>
          {message.content ? (
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                code: ({ className, children, ...props }: any) => {
                  const isInline = !className;
                  if (isInline) {
                    return (
                      <code className="bg-white/10 px-1.5 py-0.5 rounded text-xs font-mono text-jarvis-300 border border-white/5" {...props}>
                        {children}
                      </code>
                    );
                  }
                  return <CodeBlock className={className}>{children}</CodeBlock>;
                },
                a: ({ href, children }: any) => (
                  <a href={href} target="_blank" rel="noopener noreferrer" className="text-jarvis-400 hover:text-jarvis-300 underline decoration-jarvis-400/30 hover:decoration-jarvis-400/60 transition-all">
                    {children}
                  </a>
                ),
                ul: ({ children }: any) => <ul className="space-y-1 my-2 pl-4">{children}</ul>,
                ol: ({ children }: any) => <ol className="space-y-1 my-2 pl-4">{children}</ol>,
                li: ({ children }: any) => <li className="text-gray-300 marker:text-jarvis-400">{children}</li>,
                h1: ({ children }: any) => <h1 className="text-lg font-bold text-white mt-4 mb-2">{children}</h1>,
                h2: ({ children }: any) => <h2 className="text-base font-semibold text-white mt-3 mb-2 pb-1 border-b border-white/5">{children}</h2>,
                h3: ({ children }: any) => <h3 className="text-sm font-semibold text-white mt-3 mb-1">{children}</h3>,
                p: ({ children }: any) => <p className="text-gray-200 mb-2 last:mb-0 leading-relaxed">{children}</p>,
                blockquote: ({ children }: any) => (
                  <blockquote className="border-l-2 border-jarvis-400/40 pl-4 italic text-gray-400 my-3 bg-white/[0.02] py-2 pr-3 rounded-r-lg">
                    {children}
                  </blockquote>
                ),
                hr: () => <hr className="my-4 border-white/5" />,
                table: ({ children }: any) => (
                  <div className="overflow-x-auto my-3 rounded-lg border border-white/5">
                    <table className="min-w-full divide-y divide-white/5">{children}</table>
                  </div>
                ),
                th: ({ children }: any) => <th className="px-3 py-2 text-left text-xs font-medium text-gray-400 bg-white/5">{children}</th>,
                td: ({ children }: any) => <td className="px-3 py-2 text-sm text-gray-300 border-t border-white/5">{children}</td>,
              }}
            >
              {message.content}
            </ReactMarkdown>
          ) : isStreaming ? (
            <div className="typing-indicator pl-0">
              <span></span>
              <span></span>
              <span></span>
            </div>
          ) : null}
        </div>

        {/* Timestamp */}
        {message.timestamp && !isStreaming && (
          <div className={`text-[10px] mt-2 ${isUser ? "text-white/50" : "text-gray-600"}`}>
            {new Date(message.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
          </div>
        )}
      </div>
    </motion.div>
  );
};

/* ── Animated Code Block ── */
const CodeBlock: React.FC<{ className?: string; children: React.ReactNode }> = ({ className, children }) => {
  const [copied, setCopied] = useState(false);
  const language = className?.replace("language-", "") || "";

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(String(children).replace(/\n$/, ""));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {}
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 4 }}
      animate={{ opacity: 1, y: 0 }}
      className="relative group my-3"
    >
      {/* Header */}
      <div className="flex items-center justify-between px-3 py-1.5 bg-white/5 rounded-t-lg border border-white/5 border-b-0">
        <div className="flex items-center gap-2">
          <div className="flex gap-1">
            <span className="w-2.5 h-2.5 rounded-full bg-red-500/60" />
            <span className="w-2.5 h-2.5 rounded-full bg-yellow-500/60" />
            <span className="w-2.5 h-2.5 rounded-full bg-green-500/60" />
          </div>
          {language && (
            <span className="text-[10px] font-medium text-gray-500 uppercase">{language}</span>
          )}
        </div>
        <button
          onClick={handleCopy}
          className="text-[10px] font-medium text-gray-500 hover:text-gray-300 transition-colors px-2 py-0.5 rounded bg-white/5 hover:bg-white/10"
        >
          {copied ? "Copied!" : "Copy"}
        </button>
      </div>

      {/* Code */}
      <pre className="bg-surface-dark/90 border border-white/5 rounded-b-lg p-3 overflow-x-auto scrollbar-thin">
        <code className={`text-sm font-mono text-gray-200 leading-relaxed ${className || ""}`}>
          {children}
        </code>
      </pre>
    </motion.div>
  );
};

export default ChatMessage;
