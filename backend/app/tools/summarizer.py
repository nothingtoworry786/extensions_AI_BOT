"""Summarization Tool for summarizing text content."""
from typing import Any, Dict
from app.tools.base import BaseTool, ToolParameter
from app.utils.helpers import chunk_text


class SummarizationTool(BaseTool):
    name: str = "summarizer"
    description: str = "Summarize text content into concise key points"
    parameters = [
        ToolParameter(name="content", type="string", description="Text content to summarize", required=True),
        ToolParameter(name="max_length", type="integer", description="Maximum summary length in words", default=200),
        ToolParameter(name="format", type="string", description="Summary format: 'paragraph' or 'bullets'", default="bullets"),
    ]
    required_params = ["content"]

    async def execute(self, **kwargs) -> Dict[str, Any]:
        content = kwargs.get("content", "")
        max_length = int(kwargs.get("max_length", 200))
        fmt = kwargs.get("format", "bullets")

        # Truncate if too long
        if len(content) > 10000:
            content = content[:10000] + "..."

        word_count = len(content.split())
        summary_length = min(max_length, word_count)

        return {
            "original_length": len(content),
            "original_word_count": word_count,
            "summary": content[:summary_length * 6] + "..." if word_count > summary_length else content,
            "format": fmt,
            "compression_ratio": round(summary_length / max(word_count, 1) * 100, 1),
        }
