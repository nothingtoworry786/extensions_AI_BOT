/* ── Theme Toggle Component ── */
import React from "react";
import { AppSettings } from "../types";

interface ThemeToggleProps {
  theme: AppSettings["theme"];
  onThemeChange: (theme: AppSettings["theme"]) => void;
}

export const ThemeToggle: React.FC<ThemeToggleProps> = ({ theme, onThemeChange }) => {
  const themes: { value: AppSettings["theme"]; label: string; icon: string }[] = [
    { value: "dark", label: "Dark", icon: "🌙" },
    { value: "light", label: "Light", icon: "☀️" },
    { value: "system", label: "System", icon: "💻" },
  ];

  return (
    <div className="flex gap-1 p-1 bg-surface rounded-lg border border-jarvis-border">
      {themes.map(({ value, label, icon }) => (
        <button
          key={value}
          onClick={() => onThemeChange(value)}
          className={`
            flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium
            transition-all duration-200
            ${theme === value
              ? "bg-jarvis-500/20 text-jarvis-400 shadow-sm"
              : "text-gray-400 hover:text-gray-300 hover:bg-surface-lighter"
            }
          `}
        >
          <span>{icon}</span>
          <span>{label}</span>
        </button>
      ))}
    </div>
  );
};

export default ThemeToggle;
