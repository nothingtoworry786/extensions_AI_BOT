"""Research Agent - performs deep research analysis on topics."""
from typing import Any, Dict, Optional, List
from app.tools.registry import ToolRegistry
from app.agents.llm import LLMService


# ── Research Report System Prompt ──

RESEARCH_SYSTEM_PROMPT = """You are an expert research analyst producing a beautifully formatted research report.

Given a research query and collected source data, produce a comprehensive report using rich markdown.

Structure your report as follows:

## 🔍 Overview
A 2-3 sentence summary of the topic and what was found. Make it engaging.

## 📋 Key Findings
Organize findings by theme or subtopic. For each finding:
- **Clear headline** in bold for the insight
- Supporting data, quotes, or evidence
- Source attribution
- Use bullet points for readability

## 💡 Analysis & Insights
- Connect the dots between findings
- Identify patterns, contradictions, or gaps
- Provide your analytical perspective
- Draw meaningful conclusions

## 🎯 Key Takeaways
Top 3-5 most important takeaways as bullet points, followed by a concluding thought.

Formatting rules:
- Use **bold** for key terms and important numbers
- Use bullet points for lists, not numbered lists
- Use `code` for technical terms or code references
- Add `---` horizontal rules between major sections
- Keep paragraphs short (2-3 sentences max)
- Be thorough but scannable"""


# ── Page Analysis Prompts ──

PAGE_ANALYSIS_PROMPT = """You are analyzing a web page and producing a rich, insightful summary.

Given the page content, produce a well-structured analysis using markdown.

Structure your response:

## 🌐 Page Overview
2-3 sentences capturing what this page is about and its purpose.

## 📋 Key Information
Bullet list of the most important details, features, or sections from the page.

## 💡 Notable Points
Interesting observations, unique aspects, or standout content.
- What makes this page valuable
- Any surprising or noteworthy details
- Calls to action or key messages

## 🎯 Bottom Line
A single-sentence takeaway summarizing why this page matters.

Formatting rules:
- Use **bold** for important concepts
- Keep it scannable with bullet points
- Be insightful, not just descriptive"""


class ResearchAgent:
    """Specialized agent for conducting research."""

    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.llm = LLMService()

    async def process(self, query: str, context: Dict[str, Any] = None) -> tuple[str, int]:
        """Execute a research task and return a synthesized report."""
        context = context or {}
        tokens_used = 0
        findings = []
        sources_text = ""
        page_content = context.get("page_content", "")
        page_url = context.get("url", "")
        page_title = context.get("page_title", "")

        # Detect if this is a page summarization request
        is_summarize_request = self._is_page_summary_request(query, bool(page_content))

        # Step 1: Gather page content if available
        if page_content:
            content_preview = page_content[:4000]
            sources_text += f"\n### Page Content: {page_title or 'Untitled Page'}\n"
            if page_url:
                sources_text += f"URL: {page_url}\n"
            sources_text += f"\nContent:\n{content_preview}\n"
            tokens_used += 20

        # Step 2: Search for information (skip search if summarizing current page)
        if not is_summarize_request:
            search_tool = self.tool_registry.get_tool("web_search")
            if search_tool and self._needs_search(query):
                search_result = await search_tool.execute(query=query, num_results=5)
                findings.append(search_result)
                tokens_used += 50

                if isinstance(search_result, dict) and "results" in search_result:
                    for i, result in enumerate(search_result["results"], 1):
                        title = result.get("title", "Untitled")
                        snippet = result.get("snippet", "")
                        url = result.get("url", "")
                        sources_text += f"\n### Source {i}: {title}\n"
                        if url:
                            sources_text += f"URL: {url}\n"
                        if snippet:
                            sources_text += f"Content: {snippet}\n"

        # Step 3: Use LLM to synthesize a proper report
        if is_summarize_request:
            system_prompt = PAGE_ANALYSIS_PROMPT
            user_prompt = f"""Page Title: {page_title or 'Untitled'}
URL: {page_url}

Content:
{page_content[:6000] if page_content else 'No content available.'}

Please analyze this page and provide a rich summary."""
        elif sources_text.strip():
            system_prompt = RESEARCH_SYSTEM_PROMPT
            user_prompt = f"""Research Query: {query}

Collected Source Data:
{sources_text}

Please produce a well-structured research report based on the above sources."""
        else:
            system_prompt = RESEARCH_SYSTEM_PROMPT
            user_prompt = f"""Research Query: {query}

No specific source data was collected. Please provide a well-reasoned research analysis based on your general knowledge of this topic."""

        try:
            response = await self.llm.generate(
                [{"role": "user", "content": user_prompt}],
                system_prompt=system_prompt,
            )
            response_tokens = len(response.split()) * 2
            tokens_used += response_tokens
            return response, tokens_used
        except Exception:
            # Fallback: build a structured report from raw findings
            response = self._build_fallback_report(
                query=query,
                findings=findings,
                page_title=page_title,
                page_url=page_url,
                page_content=page_content,
                is_summarize=is_summarize_request,
            )
            tokens_used += len(response.split()) * 2
            return response, tokens_used

    def _is_page_summary_request(self, query: str, has_page_content: bool) -> bool:
        """Detect if the query is asking to summarize/analyze the current page."""
        if not has_page_content:
            return False
        summary_keywords = [
            "summarize", "summary", "summarise", "summarisation",
            "analyze this page", "analyse this page",
            "what is this page", "what's on this page",
            "current page", "this page",
            "overview of this",
        ]
        query_lower = query.lower()
        return any(kw in query_lower for kw in summary_keywords)

    def _needs_search(self, query: str) -> bool:
        """Determine if web search is needed."""
        research_keywords = [
            "research", "find", "search", "what is", "who is", "how does",
            "analyze", "explain", "tell me about", "information on",
            "find out", "look up", "investigate",
        ]
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in research_keywords)

    def _build_fallback_report(
        self,
        query: str,
        findings: List[Dict],
        page_title: str = "",
        page_url: str = "",
        page_content: str = "",
        is_summarize: bool = False,
    ) -> str:
        """Build a structured research report from raw findings (fallback if LLM fails)."""
        lines: List[str] = []

        # ── Title ──
        lines.append(f"# 📊 Research Report")
        lines.append("")
        lines.append(f"**Query:** {query}")
        lines.append("")
        lines.append("---")
        lines.append("")

        # ── Page Analysis Mode ──
        if is_summarize and page_content:
            lines.append("## 🌐 Page Overview")
            lines.append("")
            title_line = f"**{page_title}**" if page_title else "**Untitled Page**"
            lines.append(f"{title_line}")
            if page_url:
                lines.append(f"*URL: {page_url}*")
            lines.append("")

            # Extract and organize page content
            content = page_content[:3000]
            lines.append("### 📋 Content Summary")
            lines.append("")

            # Split into paragraphs (handle various separators)
            paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
            if not paragraphs:
                paragraphs = [p.strip() for p in content.split("\n") if len(p.strip()) > 40]
            if not paragraphs:
                paragraphs = [content[:200]]

            for para in paragraphs[:8]:
                if len(para) > 20:
                    display = para[:200] + "..." if len(para) > 200 else para
                    lines.append(f"- {display}")
            lines.append("")

            # Count stats
            word_count = len(content.split())
            line_count = len(content.splitlines())
            lines.append("### 📊 Page Statistics")
            lines.append("")
            lines.append(f"- **Word count:** ~{word_count}")
            lines.append(f"- **Line count:** {line_count}")
            lines.append(f"- **Content length:** {len(content)} characters")
            lines.append("")

            lines.append("---")
            lines.append("")
            lines.append("### 💡 Notable Points")
            lines.append("")
            # Extract meaningful sentences (avoid splitting on decimals like "2.5" or "v4.0")
            import re
            sentences = re.split(r'(?<!\.)\.(?!\d)|(?<=\w)\.(?=\s|$)', content.replace("\n", " "))
            sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 40]
            key_sentences = sentences[:5]
            for s in key_sentences:
                s_clean = s.strip().rstrip(".") + "."
                lines.append(f"- {s_clean}")
            lines.append("")

            lines.append("---")
            lines.append("")
            lines.append("### 🎯 Key Takeaways")
            lines.append("")
            lines.append(f"This page covers **{page_title or 'a topic'}** with approximately {word_count} words of content. ")
            lines.append("Review the sections above for detailed insights.")
            lines.append("")

        # ── Research Mode ──
        else:
            lines.append("## 🔍 Overview")
            lines.append("")
            if findings:
                lines.append(f"Research conducted on: **{query}**")
                lines.append("")
            else:
                lines.append(f"Analysis of: **{query}**")
                lines.append("")
            lines.append("---")
            lines.append("")

            if findings:
                lines.append("## 📋 Key Findings")
                lines.append("")

                for finding in findings:
                    if isinstance(finding, dict):
                        if "results" in finding:
                            results = finding["results"][:6]
                            for result in results:
                                title = result.get("title", "Untitled")
                                snippet = result.get("snippet", "")
                                url = result.get("url", "")
                                lines.append(f"### 🔹 {title}")
                                lines.append("")
                                if snippet:
                                    lines.append(f"{snippet}")
                                    lines.append("")
                                if url:
                                    lines.append(f"*Source: [{url}]({url})*")
                                lines.append("")
                        elif "summary" in finding:
                            lines.append(finding["summary"])
                            lines.append("")

                lines.append("---")
                lines.append("")
                lines.append("## 💡 Key Insights")
                lines.append("")
                lines.append("Based on the collected sources:")
                lines.append("")
                lines.append("- Cross-reference these findings with additional sources for verification")
                lines.append("- Consider the publication date and authority of each source")
                lines.append("- Look for patterns and connections between different sources")
                lines.append("")

            lines.append("---")
            lines.append("")
            lines.append("## 🎯 Next Steps")
            lines.append("")
            lines.append("- 🔍 **Dive deeper** — Ask follow-up questions to explore specific findings")
            lines.append("- 📄 **Extract quotes** — Get verbatim quotes from key sources")
            lines.append("- 🔄 **Compare sources** — Cross-reference information for a fuller picture")
            lines.append("- 💾 **Save notes** — Capture important insights for later reference")
            lines.append("")

        return "\n".join(lines)
