"""Documentation Parser Tool for parsing documentation pages."""
from typing import Any, Dict, Optional
import httpx
from bs4 import BeautifulSoup
from app.tools.base import BaseTool, ToolParameter
from app.utils.helpers import sanitize_html, truncate_text


class DocumentationParser(BaseTool):
    name: str = "doc_parser"
    description: str = "Parse and extract structured content from documentation pages"
    parameters = [
        ToolParameter(name="url", type="string", description="Documentation URL to parse", required=True),
        ToolParameter(name="extract_sections", type="boolean", description="Extract sections/headings", default=True),
    ]
    required_params = ["url"]

    async def execute(self, **kwargs) -> Dict[str, Any]:
        url = kwargs.get("url", "")
        extract_sections = kwargs.get("extract_sections", True)

        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                response = await client.get(url)
                response.raise_for_status()

                soup = BeautifulSoup(response.text, "lxml")

                # Remove script and style elements
                for tag in soup(["script", "style", "nav", "footer", "header"]):
                    tag.decompose()

                # Extract title
                title = soup.title.string if soup.title else ""
                title = title.strip() if title else ""

                # Extract main content
                main_content = soup.find("main") or soup.find("article") or soup.find("body")
                text = main_content.get_text(separator="\n", strip=True) if main_content else ""

                # Extract sections
                sections = []
                if extract_sections:
                    for heading in soup.find_all(["h1", "h2", "h3"]):
                        section_text = heading.get_text(strip=True)
                        next_elem = heading.find_next_sibling()
                        content_parts = []
                        while next_elem and next_elem.name not in ["h1", "h2", "h3"]:
                            if next_elem.name == "p" or next_elem.name == "li":
                                content_parts.append(next_elem.get_text(strip=True))
                            next_elem = next_elem.find_next_sibling()
                        sections.append({
                            "heading": section_text,
                            "content": " ".join(content_parts)[:500],
                        })

                return {
                    "url": url,
                    "title": title,
                    "content": truncate_text(text, 8000),
                    "sections": sections[:20],  # First 20 sections
                    "total_sections": len(sections),
                    "word_count": len(text.split()),
                }
        except Exception as e:
            return {
                "url": url,
                "error": f"Failed to parse documentation: {str(e)}",
                "content": "",
                "sections": [],
            }
