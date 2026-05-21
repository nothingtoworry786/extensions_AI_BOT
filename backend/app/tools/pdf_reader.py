"""PDF Reader Tool for extracting content from PDF files."""
from typing import Any, Dict, Optional
import io
import httpx
from app.tools.base import BaseTool, ToolParameter
from app.utils.helpers import truncate_text


class PDFReaderTool(BaseTool):
    name: str = "pdf_reader"
    description: str = "Extract and read content from PDF files via URL"
    parameters = [
        ToolParameter(name="url", type="string", description="URL of the PDF file", required=True),
        ToolParameter(name="max_pages", type="integer", description="Maximum pages to extract", default=10),
    ]
    required_params = ["url"]

    async def execute(self, **kwargs) -> Dict[str, Any]:
        url = kwargs.get("url", "")
        max_pages = int(kwargs.get("max_pages", 10))

        try:
            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                response = await client.get(url)
                response.raise_for_status()

                content = await self._extract_pdf_text(response.content, max_pages)

                return {
                    "url": url,
                    "content": content[:8000],
                    "content_length": len(content),
                    "word_count": len(content.split()),
                    "max_pages": max_pages,
                }
        except Exception as e:
            return {
                "url": url,
                "error": f"Failed to read PDF: {str(e)}",
                "content": "",
            }

    async def _extract_pdf_text(self, pdf_content: bytes, max_pages: int) -> str:
        """Extract text from PDF binary content using PyPDF2."""
        try:
            from PyPDF2 import PdfReader
            import io as io_module
            
            pdf_file = io_module.BytesIO(pdf_content)
            reader = PdfReader(pdf_file)
            
            pages = min(len(reader.pages), max_pages)
            text_parts = []
            
            for i in range(pages):
                page = reader.pages[i]
                text = page.extract_text()
                if text:
                    text_parts.append(f"[Page {i + 1}]\n{text.strip()}")
            
            return "\n\n".join(text_parts) if text_parts else "No extractable text found in PDF."
            
        except ImportError:
            # Fallback: simple text extraction from raw content
            import re
            text = pdf_content.decode("latin-1")
            text = re.sub(r'[^\x20-\x7E\n\r\t]', ' ', text)
            text = re.sub(r'\s+', ' ', text)
            return truncate_text(text.strip(), 5000)
        except Exception as e:
            return f"Error extracting PDF text: {str(e)}"
