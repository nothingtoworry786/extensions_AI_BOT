/* ── Storage Hook for Reactive Settings ── */
import { useState, useEffect, useCallback } from "react";
import { AppSettings, AuthState, Note, DEFAULT_SETTINGS } from "../types";
import storage from "../services/storage";

interface UseStorageReturn {
  settings: AppSettings;
  updateSettings: (settings: Partial<AppSettings>) => Promise<void>;
  auth: AuthState | null;
  setAuth: (auth: AuthState) => Promise<void>;
  clearAuth: () => Promise<void>;
  notes: Note[];
  loadNotes: () => Promise<void>;
  addNote: (note: Note) => Promise<void>;
  deleteNote: (id: string) => Promise<void>;
}

export function useStorage(): UseStorageReturn {
  const [settings, setSettings] = useState<AppSettings>(DEFAULT_SETTINGS);
  const [auth, setAuthState] = useState<AuthState | null>(null);
  const [notes, setNotes] = useState<Note[]>([]);

  // Load initial data
  useEffect(() => {
    storage.getSettings().then(setSettings);
    storage.getAuthState().then(setAuthState);
    storage.getNotes().then(setNotes);
  }, []);

  // Listen for settings changes from other contexts
  useEffect(() => {
    const handleStorageChange = (changes: { [key: string]: chrome.storage.StorageChange }) => {
      for (const [key, change] of Object.entries(changes)) {
        if (key === "jarvis_settings") {
          setSettings(change.newValue || DEFAULT_SETTINGS);
        }
      }
    };

    if (chrome.storage?.onChanged) {
      chrome.storage.onChanged.addListener(handleStorageChange);
      return () => chrome.storage.onChanged.removeListener(handleStorageChange);
    }
  }, []);

  const updateSettings = useCallback(async (newSettings: Partial<AppSettings>) => {
    const updated = await storage.saveSettings(newSettings);
    setSettings(updated);
  }, []);

  const setAuth = useCallback(async (authState: AuthState) => {
    await storage.saveAuthState(authState);
    setAuthState(authState);
  }, []);

  const clearAuth = useCallback(async () => {
    await storage.clearAuthState();
    setAuthState(null);
  }, []);

  const loadNotes = useCallback(async () => {
    const loaded = await storage.getNotes();
    setNotes(loaded);
  }, []);

  const addNote = useCallback(async (note: Note) => {
    await storage.addNote(note);
    setNotes((prev) => [note, ...prev]);
  }, []);

  const deleteNote = useCallback(async (id: string) => {
    await storage.deleteNote(id);
    setNotes((prev) => prev.filter((n) => n.id !== id));
  }, []);

  return {
    settings,
    updateSettings,
    auth,
    setAuth,
    clearAuth,
    notes,
    loadNotes,
    addNote,
    deleteNote,
  };
}
