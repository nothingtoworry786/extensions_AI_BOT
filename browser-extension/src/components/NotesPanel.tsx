/* ── Notes Panel Component ──
   Premium glassmorphism design with futuristic interactions.
*/
import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Note } from "../types";
import storage from "../services/storage";

export const NotesPanel: React.FC = () => {
  const [notes, setNotes] = useState<Note[]>([]);
  const [showCreate, setShowCreate] = useState(false);
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    storage.getNotes().then(setNotes);
  }, []);

  const handleCreateNote = async () => {
    if (!title.trim() || !content.trim()) return;
    const note: Note = {
      id: crypto.randomUUID(),
      title: title.trim(),
      content: content.trim(),
      tags: [],
      isPinned: false,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };
    await storage.addNote(note);
    setNotes((prev) => [note, ...prev]);
    setTitle("");
    setContent("");
    setShowCreate(false);
  };

  const handleDeleteNote = async (id: string) => {
    await storage.deleteNote(id);
    setNotes((prev) => prev.filter((n) => n.id !== id));
  };

  const filteredNotes = notes.filter(
    (note) =>
      note.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      note.content.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="flex flex-col h-full noise-bg">
      {/* Header */}
      <div className="px-4 py-3 border-b border-jarvis-border flex items-center justify-between bg-surface/50 backdrop-blur-sm">
        <div>
          <h2 className="text-sm font-semibold text-white flex items-center gap-2">
            <span className="text-gradient">Notes</span>
          </h2>
          <p className="text-xs text-gray-500 mt-0.5">{notes.length} note{notes.length !== 1 ? "s" : ""}</p>
        </div>
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={() => setShowCreate(!showCreate)}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
            showCreate
              ? "bg-red-500/10 text-red-400 border border-red-500/20"
              : "bg-jarvis-500/15 text-jarvis-400 border border-jarvis-500/20 hover:bg-jarvis-500/25"
          }`}
        >
          {showCreate ? "✕ Cancel" : "+ New Note"}
        </motion.button>
      </div>

      {/* Search */}
      <div className="px-3 py-2 border-b border-jarvis-border bg-surface/30">
        <div className="relative">
          <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search notes..."
            className="glass-input text-sm pl-9"
          />
        </div>
      </div>

      {/* Create Note */}
      <AnimatePresence>
        {showCreate && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="border-b border-jarvis-border overflow-hidden"
          >
            <div className="px-3 py-3 space-y-2">
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Note title..."
                className="glass-input text-sm"
                autoFocus
              />
              <textarea
                value={content}
                onChange={(e) => setContent(e.target.value)}
                placeholder="Write your note..."
                rows={4}
                className="glass-input text-sm resize-none"
              />
              <motion.button
                whileHover={{ scale: 1.01 }}
                whileTap={{ scale: 0.99 }}
                onClick={handleCreateNote}
                disabled={!title.trim() || !content.trim()}
                className="btn-primary text-xs w-full"
              >
                Save Note
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Notes List */}
      <div className="flex-1 overflow-y-auto px-3 py-3 space-y-2 scrollbar-thin">
        <AnimatePresence mode="popLayout">
          {filteredNotes.length === 0 ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex flex-col items-center justify-center h-full text-center px-4"
            >
              <div className="w-14 h-14 rounded-2xl bg-glass-gradient border border-jarvis-border flex items-center justify-center mb-4">
                <span className="text-2xl">📝</span>
              </div>
              <p className="text-sm text-gray-400">
                {searchQuery ? "No matching notes" : "No notes yet"}
              </p>
              <p className="text-xs text-gray-500 mt-1">
                {searchQuery ? "Try a different search" : "Create your first note"}
              </p>
            </motion.div>
          ) : (
            filteredNotes.map((note, index) => (
              <motion.div
                key={note.id}
                layout
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ delay: index * 0.03, duration: 0.2 }}
                className="glass-card rounded-xl group cursor-pointer"
              >
                <div className="p-3">
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="text-sm font-medium text-white truncate flex-1 flex items-center gap-1.5">
                      {note.isPinned && <span className="text-xs">📌</span>}
                      {note.title}
                    </h3>
                    <motion.button
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.9 }}
                      onClick={(e) => { e.stopPropagation(); handleDeleteNote(note.id); }}
                      className="opacity-0 group-hover:opacity-100 p-1 rounded-md hover:bg-red-500/10 text-gray-500 hover:text-red-400 transition-all"
                    >
                      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                      </svg>
                    </motion.button>
                  </div>
                  <p className="text-xs text-gray-400 mt-1.5 line-clamp-3 leading-relaxed">{note.content}</p>
                  <div className="flex items-center gap-2 mt-2.5">
                    <span className="text-[10px] text-gray-600">
                      {new Date(note.createdAt).toLocaleDateString(undefined, {
                        month: "short",
                        day: "numeric",
                      })}
                    </span>
                    {note.tags.length > 0 && (
                      <div className="flex gap-1">
                        {note.tags.map((tag) => (
                          <span key={tag} className="chip text-[10px]">{tag}</span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            ))
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

export default NotesPanel;
