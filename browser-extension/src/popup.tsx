/* ── Extension Popup ──
   Futuristic glassmorphism popup with quick AI actions.
*/
import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import "./styles/global.css";

function Popup() {
  const [currentUrl, setCurrentUrl] = useState("");
  const [pageTitle, setPageTitle] = useState("");

  useEffect(() => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]) {
        setCurrentUrl(tabs[0].url || "");
        setPageTitle(tabs[0].title || "");
      }
    });
  }, []);

  const openSidebar = () => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]?.id) {
        chrome.sidePanel.open({ tabId: tabs[0].id });
      }
    });
    window.close();
  };

  const quickAction = (action: string) => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]?.id) {
        chrome.sidePanel.open({ tabId: tabs[0].id });
        chrome.storage.local.set({ pendingAction: action });
      }
    });
    window.close();
  };

  const siteName = (() => {
    try {
      return new URL(currentUrl).hostname.replace("www.", "");
    } catch {
      return "this page";
    }
  })();

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="w-[340px] bg-surface-dark text-white p-0 noise-bg"
    >
      {/* Ambient glow */}
      <div className="absolute top-0 right-0 w-40 h-40 bg-jarvis-500/5 rounded-full blur-3xl pointer-events-none" />

      {/* Header */}
      <div className="relative px-4 py-3.5 bg-surface/50 border-b border-jarvis-border backdrop-blur-sm">
        <div className="flex items-center gap-2.5">
          <div className="relative">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-jarvis-500 to-cyan-500 flex items-center justify-center">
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
            <p className="text-xs text-gray-500">Intelligent Copilot</p>
          </div>
        </div>
      </div>

      {/* Page Info */}
      <div className="px-4 py-2.5 border-b border-jarvis-border bg-surface/20">
        <div className="flex items-center gap-2">
          <div className="w-1.5 h-1.5 rounded-full bg-cyan-500/60" />
          <p className="text-xs text-gray-400 truncate" title={currentUrl}>
            {pageTitle || siteName}
          </p>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="px-3 py-3 space-y-1.5">
        <p className="text-[10px] text-gray-500 font-semibold uppercase tracking-widest px-1 mb-2.5">Quick Actions</p>

        <ActionButton
          icon="📄"
          title="Summarize this page"
          subtitle={`Get key points from ${siteName}`}
          onClick={() => quickAction("summarize")}
        />
        <ActionButton
          icon="🔬"
          title="Research topic"
          subtitle="Deep dive into the content"
          onClick={() => quickAction("research")}
        />
        <ActionButton
          icon="💡"
          title="Explain this"
          subtitle="Get explanations about the content"
          onClick={() => quickAction("explain")}
        />
      </div>

      {/* Open Sidebar */}
      <div className="px-3 py-3.5 border-t border-jarvis-border bg-surface/20">
        <motion.button
          whileHover={{ scale: 1.01 }}
          whileTap={{ scale: 0.99 }}
          onClick={openSidebar}
          className="btn-primary text-sm w-full flex items-center justify-center gap-2"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
          Open Jarvis Assistant
        </motion.button>
        <p className="text-[9px] text-gray-600 text-center mt-1.5">
          <kbd className="font-mono">⌘K</kbd> to search · AI auto-detects your intent
        </p>
      </div>
    </motion.div>
  );
}

const ActionButton: React.FC<{
  icon: string;
  title: string;
  subtitle: string;
  onClick: () => void;
}> = ({ icon, title, subtitle, onClick }) => (
  <motion.button
    whileHover={{ scale: 1.01, x: 2 }}
    whileTap={{ scale: 0.99 }}
    onClick={onClick}
    className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl glass-card hover:glass-card-hover transition-all text-left group"
  >
    <span className="text-lg flex-shrink-0">{icon}</span>
    <div className="flex-1 min-w-0">
      <p className="text-xs font-medium text-gray-200 group-hover:text-white transition-colors">{title}</p>
      <p className="text-[10px] text-gray-500 truncate">{subtitle}</p>
    </div>
    <svg className="w-3.5 h-3.5 text-gray-600 group-hover:text-jarvis-400 transition-colors flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
    </svg>
  </motion.button>
);

export default Popup;
