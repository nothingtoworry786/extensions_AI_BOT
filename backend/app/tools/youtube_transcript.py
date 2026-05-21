"""YouTube Transcript Tool for fetching video transcripts."""
from typing import Any, Dict, Optional
import httpx
import re
from app.tools.base import BaseTool, ToolParameter


class YouTubeTranscriptTool(BaseTool):
    name: str = "youtube_transcript"
    description: str = "Fetch and parse YouTube video transcripts"
    parameters = [
        ToolParameter(name="video_url", type="string", description="YouTube video URL or ID", required=True),
        ToolParameter(name="language", type="string", description="Language code (e.g., 'en')", default="en"),
    ]
    required_params = ["video_url"]

    async def execute(self, **kwargs) -> Dict[str, Any]:
        video_url = kwargs.get("video_url", "")
        language = kwargs.get("language", "en")

        # Extract video ID from URL
        video_id = self._extract_video_id(video_url)
        if not video_id:
            return {"error": "Invalid YouTube URL"}

        try:
            # Fetch transcript using YouTube's API
            transcript_url = f"https://youtubetranscript.com/?v={video_id}"
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(transcript_url)
                
                if response.status_code != 200:
                    return {"error": "Transcript not available for this video"}

                data = response.json()
                
                # Parse transcript segments
                segments = []
                full_text = []
                for segment in data:
                    segments.append({
                        "text": segment.get("text", ""),
                        "duration": segment.get("duration", 0),
                        "start": segment.get("start", 0),
                    })
                    full_text.append(segment.get("text", ""))

                transcript_text = " ".join(full_text)

                return {
                    "video_id": video_id,
                    "language": language,
                    "transcript": transcript_text,
                    "segments": segments[:10],  # First 10 segments as preview
                    "total_segments": len(segments),
                    "total_words": len(transcript_text.split()),
                }
        except Exception as e:
            return {
                "video_id": video_id,
                "error": f"Failed to fetch transcript: {str(e)}",
                "transcript": "",
                "segments": [],
            }

    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extract YouTube video ID from various URL formats."""
        patterns = [
            r'(?:youtube\.com\/watch\?v=)([\w-]+)',
            r'(?:youtu\.be\/)([\w-]+)',
            r'(?:youtube\.com\/embed\/)([\w-]+)',
            r'(?:youtube\.com\/v\/)([\w-]+)',
            r'^([\w-]{11})$',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
