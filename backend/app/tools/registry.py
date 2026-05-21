"""Tool Registry for dynamic tool registration and discovery."""
from typing import Any, Dict, List, Optional, Type
from app.tools.base import BaseTool


class ToolRegistry:
    """Central registry for all available tools."""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        self._initialize_tools()

    def _initialize_tools(self):
        """Lazy-load and register all available tools."""
        if self._tools:
            return

        from app.tools.web_search import WebSearchTool
        from app.tools.summarizer import SummarizationTool
        from app.tools.notes_tool import NotesTool
        from app.tools.youtube_transcript import YouTubeTranscriptTool
        from app.tools.pdf_reader import PDFReaderTool
        from app.tools.github_analyzer import GitHubAnalyzerTool
        from app.tools.calendar_tool import CalendarTool
        from app.tools.doc_parser import DocumentationParser
        from app.tools.browser_control import BrowserControlTool

        tools = [
            WebSearchTool(),
            SummarizationTool(),
            NotesTool(),
            YouTubeTranscriptTool(),
            PDFReaderTool(),
            GitHubAnalyzerTool(),
            CalendarTool(),
            DocumentationParser(),
            BrowserControlTool(),
        ]

        for tool in tools:
            self._tools[tool.name] = tool

    def register(self, tool: BaseTool) -> None:
        """Register a new tool dynamically."""
        self._tools[tool.name] = tool

    def unregister(self, tool_name: str) -> None:
        """Remove a tool from the registry."""
        self._tools.pop(tool_name, None)

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Get a tool by name."""
        return self._tools.get(name)

    def list_tools(self) -> List[BaseTool]:
        """List all registered tools."""
        return list(self._tools.values())

    async def execute(self, tool_name: str, **kwargs) -> Any:
        """Execute a tool by name with parameters."""
        tool = self.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool '{tool_name}' not found in registry")
        return await tool.execute(**kwargs)

    def get_schemas(self) -> List[Dict[str, Any]]:
        """Get schemas for all tools (for LLM function calling)."""
        return [tool.get_schema() for tool in self._tools.values()]
