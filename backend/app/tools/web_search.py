"""Web Search Tool for searching the internet."""
from typing import Any, Dict, List, Optional
import httpx
from bs4 import BeautifulSoup
from app.tools.base import BaseTool, ToolParameter


class WebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = "Search the web for information on a given query"
    parameters = [
        ToolParameter(name="query", type="string", description="Search query", required=True),
        ToolParameter(name="num_results", type="integer", description="Number of results (1-10)", default=5),
    ]
    required_params = ["query"]

    async def execute(self, **kwargs) -> Dict[str, Any]:
        query = kwargs.get("query", "")
        num_results = min(int(kwargs.get("num_results", 5)), 10)

        # Using DuckDuckGo's API (no API key needed)
        url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1"
        
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(url)
                data = response.json()

                results = []
                # Parse abstract text
                if data.get("AbstractText"):
                    results.append({
                        "title": data.get("AbstractSource", "Result"),
                        "url": data.get("AbstractURL", ""),
                        "snippet": data.get("AbstractText", ""),
                    })

                # Parse related topics
                for topic in data.get("RelatedTopics", [])[:num_results]:
                    if "Text" in topic:
                        results.append({
                            "title": topic.get("Text", "").split(" - ")[0] if " - " in topic.get("Text", "") else topic.get("FirstURL", ""),
                            "url": topic.get("FirstURL", ""),
                            "snippet": topic.get("Text", ""),
                        })

                return {
                    "query": query,
                    "results": results[:num_results],
                    "total_results": len(results),
                }
        except Exception as e:
            return {
                "query": query,
                "results": [],
                "error": str(e),
                "total_results": 0,
            }
