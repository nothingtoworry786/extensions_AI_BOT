/* ── AI Thinking Indicator ──
   Shows live AI reasoning states with animated activity visualization.
   Displays what the AI is currently doing: analyzing, searching, reading, etc.
*/
import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";

export type ThinkingState =
  | "analyzing"
  | "searching"
  | "reading"
  | "comparing"
  | "generating"
  | "reasoning"
  | "planning"
  | "processing"
  | "idle";

interface AIThinkingIndicatorProps {
  state?: ThinkingState;
  agent?: string | null;
  workflow?: string | null;
  label?: string;
  size?: "sm" | "md" | "lg";
  showLabel?: boolean;
}

const STATE_CONFIG: Record<ThinkingState, { icon: string; label: string; color: string }> = {
  analyzing: { icon: "🔬", label: "Analyzing", color: "text-blue-400" },
  searching: { icon: "🔍", label: "Searching", color: "text-emerald-400" },
  reading: { icon: "📖", label: "Reading", color: "text-cyan-400" },
  comparing: { icon: "⚖️", label: "Comparing", color: "text-amber-400" },
  generating: { icon: "✨", label: "Generating", color: "text-purple-400" },
  reasoning: { icon: "🧠", label: "Reasoning", color: "text-pink-400" },
  planning: { icon: "📋", label: "Planning", color: "text-orange-400" },
  processing: { icon: "⚡", label: "Processing", color: "text-violet-400" },
  idle: { icon: "💬", label: "Ready", color: "text-gray-400" },
};

const AGENT_CONFIG: Record<string, { icon: string; color: string }> = {
  chat: { icon: "💬", color: "text-gray-400" },
  research: { icon: "🔍", color: "text-emerald-400" },
  coding: { icon: "💻", color: "text-purple-400" },
  lecture: { icon: "📚", color: "text-amber-400" },
  browser: { icon: "🌐", color: "text-cyan-400" },
};

export const AIThinkingIndicator: React.FC<AIThinkingIndicatorProps> = ({
  state = "idle",
  agent,
  workflow,
  label,
  size = "md",
  showLabel = true,
}) => {
  const [displayState, setDisplayState] = useState<ThinkingState>(state);
  const [phase, setPhase] = useState(0);
  const config = STATE_CONFIG[displayState] || STATE_CONFIG.idle;
  const agentConfig = agent ? AGENT_CONFIG[agent] || { icon: "🤖", color: "text-gray-400" } : null;

  // Cycle through thinking states for visual effect when "generating"
  useEffect(() => {
    if (state === "generating" || state === "processing") {
      const states: ThinkingState[] = ["analyzing", "searching", "reasoning", "generating"];
      const interval = setInterval(() => {
        setPhase((p) => {
          setDisplayState(states[p % states.length]);
          return p + 1;
        });
      }, 2500);
      return () => clearInterval(interval);
    } else {
      setDisplayState(state);
    }
  }, [state]);

  const sizeClasses = {
    sm: "px-2 py-1 gap-1.5",
    md: "px-3 py-2 gap-2",
    lg: "px-4 py-3 gap-2.5",
  };

  const dotSize = {
    sm: "w-1.5 h-1.5",
    md: "w-2 h-2",
    lg: "w-2.5 h-2.5",
  };

  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={displayState + (agent || "")}
        initial={{ opacity: 0, y: 5 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -5 }}
        transition={{ duration: 0.2 }}
        className={`flex items-center ${sizeClasses[size]} rounded-xl bg-surface-lighter/50 border border-jarvis-border/60 backdrop-blur-sm`}
      >
        {/* Animated AI Orb */}
        <div className="relative flex items-center justify-center">
          <div className={`${dotSize[size]} rounded-full bg-jarvis-500 animate-breathe`} />
          {displayState !== "idle" && (
            <motion.div
              className="absolute inset-0 rounded-full"
              animate={{
                boxShadow: [
                  "0 0 4px rgba(99,102,241,0.3)",
                  "0 0 12px rgba(99,102,241,0.6)",
                  "0 0 4px rgba(99,102,241,0.3)",
                ],
              }}
              transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
            />
          )}
        </div>

        {/* State label */}
        {showLabel && (
          <div className="flex items-center gap-1.5">
            <span className="text-xs">{config.icon}</span>
            <span className={`text-xs font-medium ${config.color}`}>
              {label || config.label}
            </span>

            {/* Agent indicator */}
            {agentConfig && displayState !== "idle" && (
              <>
                <span className="text-gray-600 text-[10px]">·</span>
                <span className={`text-[10px] font-medium ${agentConfig.color}`}>
                  {agentConfig.icon} {agent}
                </span>
              </>
            )}
          </div>
        )}

        {/* Animated dots */}{displayState !== "idle" && (
          <div className="flex gap-0.5 ml-1">
            <motion.span
              className={`${dotSize[size]} rounded-full bg-jarvis-400`}
              animate={{ y: [0, -4, 0], opacity: [0.4, 1, 0.4] }}
              transition={{ duration: 1.2, repeat: Infinity, delay: 0 }}
            />
            <motion.span
              className={`${dotSize[size]} rounded-full bg-jarvis-400`}
              animate={{ y: [0, -4, 0], opacity: [0.4, 1, 0.4] }}
              transition={{ duration: 1.2, repeat: Infinity, delay: 0.2 }}
            />
            <motion.span
              className={`${dotSize[size]} rounded-full bg-jarvis-400`}
              animate={{ y: [0, -4, 0], opacity: [0.4, 1, 0.4] }}
              transition={{ duration: 1.2, repeat: Infinity, delay: 0.4 }}
            />
          </div>
        )}
      </motion.div>
    </AnimatePresence>
  );
};

export default AIThinkingIndicator;
