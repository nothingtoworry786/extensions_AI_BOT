/* ── Settings Panel Component ──
   Premium glassmorphism design. Removed legacy mode toggles (auto-detect).
*/
import React from "react";
import { motion } from "framer-motion";
import { AppSettings } from "../types";
import { useStorage } from "../hooks/useStorage";
import { ThemeToggle } from "./ThemeToggle";

export const SettingsPanel: React.FC = () => {
  const { settings, updateSettings, auth, clearAuth } = useStorage();

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.05 },
    },
  };

  const item = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0 },
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="px-4 py-3 border-b border-jarvis-border bg-surface/50 backdrop-blur-sm">
        <h2 className="text-sm font-semibold text-white flex items-center gap-2">
          <span className="text-gradient">Settings</span>
        </h2>
        <p className="text-xs text-gray-500 mt-0.5">Configure Jarvis AI</p>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-5 scrollbar-thin">
        <motion.div variants={container} initial="hidden" animate="show" className="space-y-5">
          {/* Appearance */}
          <motion.div variants={item}>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-widest mb-3 flex items-center gap-2">
              <span className="w-1 h-3 rounded-full bg-jarvis-500/60" />
              Appearance
            </h3>
            <div className="glass-card rounded-xl overflow-hidden">
              <div className="divide-y divide-white/[0.04]">
                <SettingRow label="Theme" description="Choose your preferred appearance">
                  <ThemeToggle theme={settings.theme} onThemeChange={(theme) => updateSettings({ theme })} />
                </SettingRow>
                <SettingRow label="Font Size" description="Adjust the text size">
                  <select
                    value={settings.fontSize}
                    onChange={(e) => updateSettings({ fontSize: e.target.value as AppSettings["fontSize"] })}
                    className="bg-surface-lighter/50 border border-jarvis-border rounded-lg text-xs px-2.5 py-1.5 text-gray-200 focus:border-jarvis-500 outline-none transition-colors"
                  >
                    <option value="small">Small</option>
                    <option value="medium">Medium</option>
                    <option value="large">Large</option>
                  </select>
                </SettingRow>
                <SettingRow label="Sidebar Position" description="Which side to show the sidebar">
                  <select
                    value={settings.sidebarPosition}
                    onChange={(e) => updateSettings({ sidebarPosition: e.target.value as AppSettings["sidebarPosition"] })}
                    className="bg-surface-lighter/50 border border-jarvis-border rounded-lg text-xs px-2.5 py-1.5 text-gray-200 focus:border-jarvis-500 outline-none transition-colors"
                  >
                    <option value="left">Left</option>
                    <option value="right">Right</option>
                  </select>
                </SettingRow>
              </div>
            </div>
          </motion.div>

          {/* API Configuration */}
          <motion.div variants={item}>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-widest mb-3 flex items-center gap-2">
              <span className="w-1 h-3 rounded-full bg-cyan-500/60" />
              API Configuration
            </h3>
            <div className="glass-card rounded-xl overflow-hidden">
              <div className="divide-y divide-white/[0.04]">
                <SettingRow label="Backend URL" description="API server address">
                  <input
                    type="text"
                    value={settings.apiUrl}
                    onChange={(e) => updateSettings({ apiUrl: e.target.value })}
                    className="bg-surface-lighter/50 border border-jarvis-border rounded-lg text-xs px-2.5 py-1.5 text-gray-200 w-36 text-right focus:border-jarvis-500 outline-none transition-colors font-mono"
                  />
                </SettingRow>
                <SettingRow label="API Key" description="Optional authentication key">
                  <input
                    type="password"
                    value={settings.apiKey || ""}
                    onChange={(e) => updateSettings({ apiKey: e.target.value || undefined })}
                    className="bg-surface-lighter/50 border border-jarvis-border rounded-lg text-xs px-2.5 py-1.5 text-gray-200 w-28 text-right focus:border-jarvis-500 outline-none transition-colors"
                    placeholder="••••••••"
                  />
                </SettingRow>
              </div>
            </div>
          </motion.div>

          {/* Features */}
          <motion.div variants={item}>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-widest mb-3 flex items-center gap-2">
              <span className="w-1 h-3 rounded-full bg-purple-500/60" />
              Features
            </h3>
            <div className="glass-card rounded-xl overflow-hidden">
              <div className="divide-y divide-white/[0.04]">
                <ToggleRow
                  label="Auto-Summarize"
                  description="Automatically summarize pages when opened"
                  enabled={settings.autoSummarize}
                  onChange={(v) => updateSettings({ autoSummarize: v })}
                />
                <ToggleRow
                  label="Streaming Responses"
                  description="Stream AI responses in real-time"
                  enabled={settings.streamingEnabled}
                  onChange={(v) => updateSettings({ streamingEnabled: v })}
                />
                <ToggleRow
                  label="Save History"
                  description="Keep conversation history across sessions"
                  enabled={settings.saveHistory}
                  onChange={(v) => updateSettings({ saveHistory: v })}
                />
              </div>
            </div>
          </motion.div>

          {/* Account */}
          <motion.div variants={item}>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-widest mb-3 flex items-center gap-2">
              <span className="w-1 h-3 rounded-full bg-emerald-500/60" />
              Account
            </h3>
            <div className="glass-card rounded-xl p-4">
              {auth?.isAuthenticated ? (
                <div className="space-y-3">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-gradient-to-br from-jarvis-500 to-purple-600 flex items-center justify-center text-xs font-bold text-white">
                      {auth.user?.email?.[0]?.toUpperCase() || "J"}
                    </div>
                    <div>
                      <p className="text-sm text-gray-200">{auth.user?.fullName || auth.user?.username}</p>
                      <p className="text-xs text-gray-500">{auth.user?.email}</p>
                    </div>
                  </div>
                  <motion.button
                    whileHover={{ scale: 1.01 }}
                    whileTap={{ scale: 0.99 }}
                    onClick={clearAuth}
                    className="btn-glass text-xs w-full"
                  >
                    Sign Out
                  </motion.button>
                </div>
              ) : (
                <div className="text-center py-2">
                  <p className="text-sm text-gray-400">Not signed in</p>
                  <p className="text-xs text-gray-500 mt-1">Some features may require authentication</p>
                </div>
              )}
            </div>
          </motion.div>

          {/* About */}
          <motion.div variants={item}>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-widest mb-3 flex items-center gap-2">
              <span className="w-1 h-3 rounded-full rounded-full bg-amber-500/60" />
              About
            </h3>
            <div className="glass-card rounded-xl p-4">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-jarvis-500 to-cyan-500 flex items-center justify-center">
                  <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <div>
                  <p className="text-sm font-semibold text-white">Jarvis AI</p>
                  <p className="text-xs text-gray-500">v1.0.0 · AI-powered browser copilot</p>
                </div>
              </div>
              <p className="text-xs text-gray-500 leading-relaxed">
                Built with React + FastAPI. Jarvis AI is your intelligent browser companion
                that understands context and adapts to your workflow automatically.
              </p>
            </div>
          </motion.div>
        </motion.div>
      </div>
    </div>
  );
};

/* ── Setting Row Component ── */
const SettingRow: React.FC<{
  label: string;
  description?: string;
  children: React.ReactNode;
}> = ({ label, description, children }) => (
  <div className="flex items-center justify-between px-4 py-3">
    <div className="flex-1 min-w-0 pr-4">
      <p className="text-sm text-gray-200">{label}</p>
      {description && <p className="text-xs text-gray-500 mt-0.5">{description}</p>}
    </div>
    <div className="flex-shrink-0">{children}</div>
  </div>
);

/* ── Toggle Row Component ── */
const ToggleRow: React.FC<{
  label: string;
  description?: string;
  enabled: boolean;
  onChange: (enabled: boolean) => void;
}> = ({ label, description, enabled, onChange }) => (
  <div className="flex items-center justify-between px-4 py-3">
    <div className="flex-1 min-w-0 pr-4">
      <p className="text-sm text-gray-200">{label}</p>
      {description && <p className="text-xs text-gray-500 mt-0.5">{description}</p>}
    </div>
    <motion.button
      whileTap={{ scale: 0.95 }}
      onClick={() => onChange(!enabled)}
      className={`relative w-10 h-6 rounded-full transition-all duration-300 flex-shrink-0 ${
        enabled
          ? "bg-jarvis-500 shadow-glow"
          : "bg-glass-white border border-jarvis-border"
      }`}
    >
      <motion.span
        animate={{ x: enabled ? 18 : 2 }}
        transition={{ type: "spring", stiffness: 500, damping: 30 }}
        className="absolute top-1 left-0.5 w-4 h-4 rounded-full bg-white shadow-lg"
      />
    </motion.button>
  </div>
);

export default SettingsPanel;
