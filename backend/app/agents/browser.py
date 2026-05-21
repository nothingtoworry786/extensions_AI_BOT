"""Browser Agent - browser automation and page interaction."""
from typing import Any, Dict, Optional
from app.tools.registry import ToolRegistry


class BrowserAgent:
    """Specialized agent for browser-related operations."""

    def __init__(self):
        self.tool_registry = ToolRegistry()

    async def process(self, query: str, context: Dict[str, Any] = None) -> tuple[str, int]:
        """Process a browser-related request."""
        context = context or {}
        tokens_used = 0
        page_content = context.get("page_content", "")
        url = context.get("url", "")
        selected_text = context.get("selected_text", "")
        page_title = context.get("page_title", "")

        # Determine the action based on query
        action = self._determine_action(query)

        response = ""
        if action == "summarize":
            response = await self._summarize_page(page_content, url, page_title)
            tokens_used += 50
        elif action == "extract":
            response = self._extract_content(page_content, url, page_title)
        elif action == "analyze":
            response = self._analyze_page(page_content, url, page_title, selected_text)
        else:
            response = self._general_browser_help(query, url, page_title, page_content)

        return response, tokens_used + len(response.split()) * 2

    def _determine_action(self, query: str) -> str:
        """Determine the browser action from the query."""
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["summarize", "summary", "tl;dr"]):
            return "summarize"
        elif any(kw in query_lower for kw in ["extract", "get content", "read page"]):
            return "extract"
        elif any(kw in query_lower for kw in ["analyze", "what's on", "what is this"]):
            return "analyze"
        return "general"

    async def _summarize_page(self, content: str, url: str, title: str) -> str:
        """Generate a page summary."""
        if not content:
            return "No page content available to summarize."

        summarizer = self.tool_registry.get_tool("summarizer")
        if summarizer:
            summary_result = await summarizer.execute(content=content, max_length=300)

        parts = [
            f"# 📄 Page Summary: {title or 'Untitled'}",
            f"**URL:** {url}",
            f"**Content length:** {len(content)} characters",
            "",
            "## Key Information",
            content[:1000] + "..." if len(content) > 1000 else content,
        ]
        return "\n".join(parts)

    def _extract_content(self, content: str, url: str, title: str) -> str:
        """Extract and structure page content."""
        if not content:
            return "No content available to extract."

        return (
            f"# 📋 Content Extraction\n\n"
            f"**Page:** {title or 'Untitled'}\n"
            f"**URL:** {url}\n"
            f"**Content Preview:**\n\n"
            f"{content[:2000]}{'...' if len(content) > 2000 else ''}\n\n"
            f"_Use 'research mode' for deeper analysis_"
        )

    def _analyze_page(self, content: str, url: str, title: str, selected_text: str) -> str:
        """Analyze page structure and content."""
        word_count = len(content.split()) if content else 0
        parts = [
            f"# 🔍 Page Analysis",
            f"**Title:** {title or 'N/A'}",
            f"**URL:** {url}",
            f"**Word count:** ~{word_count}",
            f"**Reading time:** ~{max(1, word_count // 200)} min",
        ]
        if selected_text:
            parts.append(f"\n**Selected text:** \"{selected_text[:200]}\"")
        return "\n".join(parts)

    def _general_browser_help(self, query: str, url: str, title: str, content: str) -> str:
        """General browser assistance."""
        return (
            f"# 🌐 Browser Assistant\n\n"
            f"**Current page:** {title or 'Unknown'}\n"
            f"**URL:** {url}\n\n"
            f"Available actions:\n"
            f"• **Summarize** this page\n"
            f"• **Extract** content\n"
            f"• **Analyze** page structure\n"
            f"• **Ask questions** about the content\n\n"
            f"Your request: *{query}*"
        )
