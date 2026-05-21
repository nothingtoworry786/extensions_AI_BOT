/* ── Research Panel Component ── */
import React, { useState } from "react";
import { PageContent, ResearchProject } from "../types";

interface ResearchPanelProps {
  pageContent: PageContent | null;
}

export const ResearchPanel: React.FC<ResearchPanelProps> = ({ pageContent }) => {
  const [query, setQuery] = useState("");
  const [projects, setProjects] = useState<ResearchProject[]>([]);
  const [isResearching, setIsResearching] = useState(false);

  const handleStartResearch = async () => {
    if (!query.trim()) return;
    setIsResearching(true);

    // Simulate research (in production, call API)
    setTimeout(() => {
      const newProject: ResearchProject = {
        id: crypto.randomUUID(),
        title: query.substring(0, 50),
        query,
        status: "completed",
        sources: [
          { id: "1", url: "https://example.com", title: "Source 1", contentType: "article", relevanceScore: 0.95 },
        ],
        findings: [
          { id: "1", keyFinding: "Research finding based on your query", importance: "high", tags: ["research"] },
        ],
        createdAt: new Date().toISOString(),
      };
      setProjects((prev) => [newProject, ...prev]);
      setIsResearching(false);
    }, 2000);
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="px-4 py-3 border-b border-jarvis-border">
        <h2 className="text-sm font-semibold text-white flex items-center gap-2">
          <span>🔬</span> Research Mode
        </h2>
        <p className="text-xs text-gray-500 mt-0.5">Deep research analysis on any topic</p>
      </div>

      {/* Research Input */}
      <div className="px-3 py-3 border-b border-jarvis-border">
        <div className="flex gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleStartResearch()}
            placeholder="Enter research topic..."
            className="input-field text-sm flex-1"
          />
          <button
            onClick={handleStartResearch}
            disabled={!query.trim() || isResearching}
            className="btn-primary text-sm flex items-center gap-1.5"
          >
            {isResearching ? (
              <>
                <svg className="w-4 h-4 animate-spin" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Researching
              </>
            ) : (
              "Start"
            )}
          </button>
        </div>

        {/* Quick research topics */}
        {pageContent && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            <button
              onClick={() => setQuery(`Summarize and analyze: ${pageContent.title}`)}
              className="chip text-xs"
            >
              📄 Analyze page
            </button>
            <button
              onClick={() => setQuery(`Find related research on: ${pageContent.title}`)}
              className="chip text-xs"
            >
              🔍 Related topics
            </button>
          </div>
        )}
      </div>

      {/* Results */}
      <div className="flex-1 overflow-y-auto px-3 py-3 space-y-3">
        {projects.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className="w-12 h-12 rounded-xl bg-jarvis-500/10 flex items-center justify-center mb-3">
              <span className="text-2xl">🔬</span>
            </div>
            <p className="text-sm text-gray-400">No research projects yet</p>
            <p className="text-xs text-gray-500 mt-1">Enter a topic above to start researching</p>
          </div>
        ) : (
          projects.map((project) => (
            <div
              key={project.id}
              className="p-3 rounded-xl bg-surface-light border border-jarvis-border hover:border-jarvis-500/30 transition-all"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex-1 min-w-0">
                  <h3 className="text-sm font-medium text-white truncate">{project.title}</h3>
                  <p className="text-xs text-gray-500 mt-0.5">{project.query}</p>
                </div>
                <span className={`chip text-xs ${project.status === "completed" ? "chip-active" : ""}`}>
                  {project.status === "completed" ? "✅ Done" : project.status === "in_progress" ? "⏳ Processing" : "📝 Draft"}
                </span>
              </div>

              {/* Sources */}
              {project.sources.length > 0 && (
                <div className="mt-2">
                  <p className="text-xs text-gray-500 mb-1">Sources ({project.sources.length})</p>
                  <div className="space-y-1">
                    {project.sources.map((source) => (
                      <div key={source.id} className="flex items-center gap-2 text-xs text-gray-400">
                        <span className="w-1.5 h-1.5 rounded-full bg-jarvis-400/50" />
                        <span className="truncate">{source.title || source.url}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Findings */}
              {project.findings.length > 0 && (
                <div className="mt-2">
                  <p className="text-xs text-gray-500 mb-1">Key Findings</p>
                  {project.findings.map((finding) => (
                    <div
                      key={finding.id}
                      className={`text-xs p-2 rounded-lg mt-1 ${
                        finding.importance === "high"
                          ? "bg-jarvis-500/10 border border-jarvis-500/20 text-jarvis-300"
                          : "bg-surface-lighter text-gray-300"
                      }`}
                    >
                      {finding.keyFinding}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default ResearchPanel;
