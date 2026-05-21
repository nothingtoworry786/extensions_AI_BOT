/* ── Transcript Viewer Component ── */
import React, { useState } from "react";

interface TranscriptSegment {
  text: string;
  start: number;
  duration: number;
}

export const TranscriptViewer: React.FC = () => {
  const [url, setUrl] = useState("");
  const [transcript, setTranscript] = useState<TranscriptSegment[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFetchTranscript = async () => {
    if (!url.trim()) return;
    setIsLoading(true);
    setError("");

    // Extract video ID from URL
    const videoId = extractVideoId(url);
    if (!videoId) {
      setError("Invalid YouTube URL");
      setIsLoading(false);
      return;
    }

    try {
      const response = await fetch(`https://youtubetranscript.com/?v=${videoId}`);
      if (!response.ok) throw new Error("Transcript not available");

      const data = await response.json();
      const segments: TranscriptSegment[] = data.map((segment: any) => ({
        text: segment.text,
        start: segment.start,
        duration: segment.duration,
      }));

      setTranscript(segments);
    } catch (err) {
      setError("Failed to fetch transcript. The video may not have captions.");
    } finally {
      setIsLoading(false);
    }
  };

  const extractVideoId = (videoUrl: string): string | null => {
    const patterns = [
      /(?:youtube\.com\/watch\?v=)([\w-]+)/,
      /(?:youtu\.be\/)([\w-]+)/,
      /(?:youtube\.com\/embed\/)([\w-]+)/,
      /^([\w-]{11})$/,
    ];

    for (const pattern of patterns) {
      const match = videoUrl.match(pattern);
      if (match) return match[1];
    }
    return null;
  };

  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  const handleCopyTranscript = () => {
    const text = transcript.map((s) => s.text).join(" ");
    navigator.clipboard.writeText(text);
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="px-4 py-3 border-b border-jarvis-border">
        <h2 className="text-sm font-semibold text-white flex items-center gap-2">
          <span>📹</span> Transcript Viewer
        </h2>
        <p className="text-xs text-gray-500 mt-0.5">Fetch and view YouTube video transcripts</p>
      </div>

      {/* Input */}
      <div className="px-3 py-3 border-b border-jarvis-border">
        <div className="flex gap-2">
          <input
            type="text"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleFetchTranscript()}
            placeholder="Paste YouTube URL..."
            className="input-field text-sm flex-1"
          />
          <button
            onClick={handleFetchTranscript}
            disabled={!url.trim() || isLoading}
            className="btn-primary text-sm flex items-center gap-1.5"
          >
            {isLoading ? (
              <>
                <svg className="w-4 h-4 animate-spin" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Loading
              </>
            ) : (
              "Fetch"
            )}
          </button>
        </div>
        {error && <p className="text-xs text-red-400 mt-1.5">{error}</p>}
      </div>

      {/* Transcript */}
      <div className="flex-1 overflow-y-auto px-3 py-3">
        {transcript.length > 0 ? (
          <div className="space-y-1">
            {/* Copy button */}
            <div className="flex items-center justify-between mb-2">
              <p className="text-xs text-gray-500">
                {transcript.length} segments · ~{transcript.reduce((acc, s) => acc + s.text.split(" ").length, 0)} words
              </p>
              <button onClick={handleCopyTranscript} className="chip text-xs">
                📋 Copy
              </button>
            </div>

            {transcript.map((segment, index) => (
              <div
                key={index}
                className="flex gap-3 p-2 rounded-lg hover:bg-surface-light transition-colors group"
              >
                <span className="text-xs text-jarvis-400 font-mono flex-shrink-0 w-10 text-right">
                  {formatTime(segment.start)}
                </span>
                <p className="text-xs text-gray-300">{segment.text}</p>
              </div>
            ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className="w-12 h-12 rounded-xl bg-jarvis-500/10 flex items-center justify-center mb-3">
              <span className="text-2xl">📹</span>
            </div>
            <p className="text-sm text-gray-400">No transcript loaded</p>
            <p className="text-xs text-gray-500 mt-1">Enter a YouTube URL above to fetch the transcript</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default TranscriptViewer;
