"""Lecture Agent - educational lecture and learning assistance."""
from typing import Any, Dict, Optional
from app.tools.registry import ToolRegistry


class LectureAgent:
    """Specialized agent for educational lecture assistance."""

    def __init__(self):
        self.tool_registry = ToolRegistry()

    async def process(self, query: str, context: Dict[str, Any] = None) -> tuple[str, int]:
        """Process a lecture-related request."""
        context = context or {}
        tokens_used = 0
        content = context.get("page_content", "")
        url = context.get("url", "")

        # Check if we have YouTube transcript context
        transcript = None
        if "youtube" in url.lower() or "youtu.be" in url.lower():
            transcript_tool = self.tool_registry.get_tool("youtube_transcript")
            if transcript_tool:
                transcript_result = await transcript_tool.execute(video_url=url)
                if not transcript_result.get("error"):
                    transcript = transcript_result.get("transcript", "")
                    tokens_used += 50

        # Generate lecture-style response
        response = self._generate_lecture_response(query, content, transcript, url)

        return response, tokens_used + len(response.split()) * 2

    def _generate_lecture_response(
        self, query: str, content: str, transcript: Optional[str], url: str
    ) -> str:
        """Generate a structured lecture response."""
        parts = ["# 📚 Lecture Mode\n"]

        if transcript:
            parts.append("## YouTube Video Analysis")
            parts.append(f"📺 **Video URL:** {url}")
            parts.append(f"📝 **Transcript length:** {len(transcript)} characters")
            parts.append(f"📖 **Word count:** ~{len(transcript.split())} words")
            parts.append("")
            parts.append("### Key Topics")
            parts.append("I've analyzed the video content. Here are the main themes:")
            parts.append("")
            sentences = transcript.split('.')
            key_points = [s.strip() for s in sentences[:5] if len(s.strip()) > 20]
            for i, point in enumerate(key_points, 1):
                parts.append(f"{i}. {point}.")
            parts.append("")

        if content:
            parts.append("## Page Content Summary")
            parts.append(f"Content length: {len(content)} characters")
            parts.append(f"Estimated reading time: {max(1, len(content.split()) // 200)} min")
            parts.append("")

        parts.append("## How can I help?")
        parts.append("I can assist with:")
        parts.append("• **Explain concepts** from the lecture/video")
        parts.append("• **Generate study notes** from the content")
        parts.append("• **Create flashcards** for key concepts")
        parts.append("• **Answer questions** about the material")
        parts.append("• **Provide examples** and practice problems")
        parts.append("")
        parts.append(f"Your question: *{query}*")

        return "\n".join(parts)
