/* ── Floating Assistant Button ──
   Futuristic AI-powered floating action button with glassmorphism,
   animated pulse rings, and intelligent visibility behavior.
*/
import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";

interface FloatingButtonProps {
  onClick: () => void;
  isOpen?: boolean;
}

export const FloatingButton: React.FC<FloatingButtonProps> = ({ onClick, isOpen }) => {
  const [isHovered, setIsHovered] = useState(false);
  const [isVisible, setIsVisible] = useState(true);
  const [lastScrollY, setLastScrollY] = useState(0);

  // Hide on scroll down, show on scroll up
  useEffect(() => {
    const handleScroll = () => {
      const currentScrollY = window.scrollY;
      setIsVisible(currentScrollY < lastScrollY || currentScrollY < 100);
      setLastScrollY(currentScrollY);
    };
    window.addEventListener("scroll", handleScroll, { passive: true });
    return () => window.removeEventListener("scroll", handleScroll);
  }, [lastScrollY]);

  return (
    <AnimatePresence>
      {!isOpen && (
        <motion.button
          initial={{ opacity: 0, scale: 0.8, y: 20 }}
          animate={{
            opacity: isVisible ? 1 : 0,
            scale: isVisible ? 1 : 0.9,
            y: isVisible ? 0 : 10,
          }}
          exit={{ opacity: 0, scale: 0.8, y: 20 }}
          transition={{ duration: 0.3, ease: [0.34, 1.56, 0.64, 1] }}
          onMouseEnter={() => setIsHovered(true)}
          onMouseLeave={() => setIsHovered(false)}
          onClick={onClick}
          className="fixed bottom-6 right-6 z-[9999] group"
        >
          {/* Main Button */}
          <div className="relative">
            {/* Glow rings */}
            <motion.span
              className="absolute inset-[-4px] rounded-full border border-jarvis-500/20"
              animate={{ scale: [1, 1.1, 1], opacity: [0.5, 0.2, 0.5] }}
              transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
            />
            <motion.span
              className="absolute inset-[-8px] rounded-full border border-jarvis-400/10"
              animate={{ scale: [1, 1.15, 1], opacity: [0.3, 0.1, 0.3] }}
              transition={{ duration: 4, repeat: Infinity, ease: "easeInOut", delay: 0.5 }}
            />

            {/* Button */}
            <div
              className={`
                relative w-14 h-14 rounded-full
                bg-gradient-to-br from-jarvis-500 via-jarvis-500 to-purple-600
                shadow-lg
                flex items-center justify-center
                transition-all duration-300 ease-out cursor-pointer
                ${isHovered ? "shadow-xl shadow-jarvis-500/30" : "shadow-jarvis-500/20"}
              `}
            >
              {/* Icon */}
              <motion.svg
                animate={{ rotate: isHovered ? 15 : 0, scale: isHovered ? 1.1 : 1 }}
                transition={{ type: "spring", stiffness: 300, damping: 15 }}
                className="w-6 h-6 text-white relative z-10"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
                strokeWidth={2}
              >
                <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </motion.svg>

              {/* Shimmer overlay */}
              <div className="absolute inset-0 rounded-full overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-tr from-transparent via-white/10 to-transparent -translate-x-full group-hover:translate-x-full transition-transform duration-700" />
              </div>
            </div>

            {/* Tooltip */}
            <motion.div
              initial={false}
              animate={{ opacity: isHovered ? 1 : 0, x: isHovered ? 0 : -4 }}
              className="absolute right-16 top-1/2 -translate-y-1/2 pointer-events-none"
            >
              <div className="px-3 py-1.5 rounded-lg bg-surface border border-jarvis-border shadow-lg whitespace-nowrap">
                <p className="text-xs font-medium text-gray-200">Ask Jarvis AI</p>
                <span className="text-[10px] text-gray-500">⌘K to search</span>
              </div>
            </motion.div>
          </div>
        </motion.button>
      )}
    </AnimatePresence>
  );
};

export default FloatingButton;
