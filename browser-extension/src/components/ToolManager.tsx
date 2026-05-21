/* ── Tool Manager Component ── */
import React, { useState, useEffect } from "react";
import { ToolDefinition } from "../types";
import api from "../services/api";

export const ToolManager: React.FC = () => {
  const [tools, setTools] = useState<ToolDefinition[]>([]);
  const [selectedTool, setSelectedTool] = useState<ToolDefinition | null>(null);
  const [paramValues, setParamValues] = useState<Record<string, string>>({});
  const [result, setResult] = useState<string>("");
  const [isExecuting, setIsExecuting] = useState(false);

  useEffect(() => {
    loadTools();
  }, []);

  const loadTools = async () => {
    try {
      const response = await api.listTools();
      setTools(response.tools);
    } catch {
      // Fallback: show available tools from types
      setTools([
        {
          name: "web_search",
          description: "Search the web for information",
          parameters: [
            { name: "query", type: "string", description: "Search query", required: true },
            { name: "num_results", type: "integer", description: "Number of results", required: false },
          ],
        },
        {
          name: "summarizer",
          description: "Summarize text content",
          parameters: [
            { name: "content", type: "string", description: "Text to summarize", required: true },
            { name: "max_length", type: "integer", description: "Max summary length", required: false },
          ],
        },
        {
          name: "youtube_transcript",
          description: "Fetch YouTube video transcripts",
          parameters: [
            { name: "video_url", type: "string", description: "YouTube video URL", required: true },
          ],
        },
        {
          name: "github_analyzer",
          description: "Analyze GitHub repositories",
          parameters: [
            { name: "repo_url", type: "string", description: "Repository URL", required: true },
          ],
        },
      ]);
    }
  };

  const handleExecute = async () => {
    if (!selectedTool) return;
    setIsExecuting(true);
    setResult("");

    try {
      const params: Record<string, unknown> = {};
      selectedTool.parameters.forEach((param) => {
        if (paramValues[param.name]) {
          params[param.name] = paramValues[param.name];
        }
      });

      const response = await api.executeTool(selectedTool.name, params);
      setResult(JSON.stringify(response, null, 2));
    } catch (error) {
      setResult(`Error: ${(error as Error).message}`);
    } finally {
      setIsExecuting(false);
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="px-4 py-3 border-b border-jarvis-border">
        <h2 className="text-sm font-semibold text-white flex items-center gap-2">
          <span>🔧</span> Tool Manager
        </h2>
        <p className="text-xs text-gray-500 mt-0.5">{tools.length} tools available</p>
      </div>

      <div className="flex flex-1 overflow-hidden">
        {/* Tool List */}
        <div className="w-1/2 border-r border-jarvis-border overflow-y-auto">
          {tools.map((tool) => (
            <button
              key={tool.name}
              onClick={() => {
                setSelectedTool(tool);
                setParamValues({});
                setResult("");
              }}
              className={`
                w-full text-left px-3 py-3 border-b border-jarvis-border/50 
                transition-all duration-200
                ${selectedTool?.name === tool.name
                  ? "bg-jarvis-500/10 border-l-2 border-l-jarvis-500"
                  : "hover:bg-surface-light border-l-2 border-l-transparent"
                }
              `}
            >
              <p className="text-sm font-medium text-white truncate">{tool.name}</p>
              <p className="text-xs text-gray-500 mt-0.5 line-clamp-2">{tool.description}</p>
            </button>
          ))}
        </div>

        {/* Tool Details */}
        <div className="flex-1 overflow-y-auto p-3">
          {selectedTool ? (
            <div className="space-y-3 animate-fade-in">
              <div>
                <h3 className="text-sm font-semibold text-white">{selectedTool.name}</h3>
                <p className="text-xs text-gray-400 mt-1">{selectedTool.description}</p>
              </div>

              {/* Parameters */}
              {selectedTool.parameters.length > 0 && (
                <div className="space-y-2">
                  <p className="text-xs font-medium text-gray-400 uppercase">Parameters</p>
                  {selectedTool.parameters.map((param) => (
                    <div key={param.name}>
                      <label className="flex items-center gap-1 text-xs text-gray-300 mb-1">
                        {param.name}
                        {param.required && <span className="text-red-400">*</span>}
                      </label>
                      <input
                        type="text"
                        value={paramValues[param.name] || ""}
                        onChange={(e) =>
                          setParamValues((prev) => ({ ...prev, [param.name]: e.target.value }))
                        }
                        placeholder={param.description}
                        className="input-field text-xs"
                      />
                    </div>
                  ))}
                </div>
              )}

              <button
                onClick={handleExecute}
                disabled={isExecuting}
                className="btn-primary text-xs w-full flex items-center justify-center gap-1.5"
              >
                {isExecuting ? (
                  <>
                    <svg className="w-3.5 h-3.5 animate-spin" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                    Executing...
                  </>
                ) : (
                  "▶ Execute"
                )}
              </button>

              {/* Result */}
              {result && (
                <div className="mt-2">
                  <p className="text-xs font-medium text-gray-400 mb-1">Result</p>
                  <pre className="bg-surface-dark border border-jarvis-border rounded-lg p-3 text-xs text-gray-300 overflow-x-auto max-h-[300px]">
                    {result}
                  </pre>
                </div>
              )}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="w-12 h-12 rounded-xl bg-jarvis-500/10 flex items-center justify-center mb-3">
                <span className="text-2xl">🔧</span>
              </div>
              <p className="text-sm text-gray-400">Select a tool</p>
              <p className="text-xs text-gray-500 mt-1">Choose a tool from the list to configure and execute</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ToolManager;
