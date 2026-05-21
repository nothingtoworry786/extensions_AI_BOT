"""Coding Agent - programming and code assistance."""
from typing import Any, Dict, Optional
from app.tools.registry import ToolRegistry


class CodingAgent:
    """Specialized agent for coding and programming assistance."""

    def __init__(self):
        self.tool_registry = ToolRegistry()

    async def process(self, query: str, context: Dict[str, Any] = None) -> tuple[str, int]:
        """Process a coding-related request."""
        context = context or {}
        tokens_used = 0
        url = context.get("url", "")
        page_content = context.get("page_content", "")

        # Check if we should analyze a GitHub repo
        github_analysis = None
        if "github.com" in url:
            github_tool = self.tool_registry.get_tool("github_analyzer")
            if github_tool:
                github_analysis = await github_tool.execute(repo_url=url, action="info")
                tokens_used += 30

        # Check if we need to search for code solutions
        search_results = None
        if self._needs_code_search(query):
            search_tool = self.tool_registry.get_tool("web_search")
            if search_tool:
                search_results = await search_tool.execute(query=f"programming {query}", num_results=3)
                tokens_used += 30

        response = self._generate_coding_response(query, github_analysis, search_results, page_content)

        return response, tokens_used + len(response.split()) * 2

    def _needs_code_search(self, query: str) -> bool:
        """Determine if code search is needed."""
        code_keywords = [
            "how to", "code", "function", "bug", "error", "implement",
            "syntax", "api", "library", "framework", "algorithm",
        ]
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in code_keywords)

    def _generate_coding_response(
        self, query: str, github_analysis: Optional[dict],
        search_results: Optional[dict], page_content: str
    ) -> str:
        """Generate a structured coding response."""
        parts = ["# 💻 Coding Mode\n"]

        if github_analysis and not github_analysis.get("error"):
            parts.append("## GitHub Repository Analysis")
            parts.append(f"📦 **{github_analysis.get('name', 'N/A')}**")
            parts.append(f"📝 {github_analysis.get('description', 'No description')}")
            parts.append(f"⭐ Stars: {github_analysis.get('stars', 0)} | 🍴 Forks: {github_analysis.get('forks', 0)}")
            parts.append(f"🔤 Language: {github_analysis.get('language', 'N/A')}")
            parts.append(f"📋 License: {github_analysis.get('license', 'N/A')}")
            topics = github_analysis.get('topics', [])
            if topics:
                parts.append(f"🏷️ Topics: {', '.join(topics[:5])}")
            parts.append("")

        if search_results:
            results = search_results.get("results", [])
            if results:
                parts.append("## Related Resources")
                for r in results[:3]:
                    parts.append(f"• **{r.get('title', 'Resource')}**")
                    parts.append(f"  {r.get('snippet', '')}")
                parts.append("")

        parts.append("## How can I help?")
        parts.append("I can assist with:")
        parts.append("• **Write code** - Implement functions, components, or full programs")
        parts.append("• **Debug** - Find and fix bugs in your code")
        parts.append("• **Review** - Review code for improvements")
        parts.append("• **Explain** - Explain code concepts and patterns")
        parts.append("• **Refactor** - Suggest code improvements and best practices")
        parts.append("")
        parts.append(f"Your query: *{query}*")

        return "\n".join(parts)
