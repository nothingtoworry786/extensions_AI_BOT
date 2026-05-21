"""Intent Classifier — AI-powered system for detecting user intent and routing to the correct agent.

Analyzes user messages + page context to determine:
- What the user wants to do (intent type)
- Which agent should handle it
- Which tools are needed
- What workflow to activate
- What UI to show
"""

from typing import Any, Dict, List, Optional, Tuple
from enum import Enum
from app.agents.llm import LLMService


# ── Intent Types ──

class IntentType(str, Enum):
    SUMMARIZE = "summarize"
    RESEARCH = "research"
    CODING = "coding"
    LECTURE = "lecture"
    NOTE_TAKING = "note_taking"
    TOOL_EXECUTION = "tool_execution"
    PRODUCTIVITY = "productivity"
    TRANSCRIPT_ANALYSIS = "transcript_analysis"
    RESOURCE_DISCOVERY = "resource_discovery"
    GENERAL_CHAT = "general_chat"
    EXPLAIN = "explain"
    COMPARE = "compare"
    ANALYZE_CODE = "analyze_code"
    DEBUG = "debug"
    SEARCH = "search"


class AgentType(str, Enum):
    CHAT = "chat"
    RESEARCH = "research"
    CODING = "coding"
    LECTURE = "lecture"
    BROWSER = "browser"


class WorkflowType(str, Enum):
    QUICK_ANSWER = "quick_answer"
    DEEP_RESEARCH = "deep_research"
    CODE_REVIEW = "code_review"
    TUTORIAL = "tutorial"
    PAGE_SUMMARY = "page_summary"
    COMPARISON = "comparison"
    BRAINSTORM = "brainstorm"
    TRANSCRIPT = "transcript"
    NOTE = "note"


# ── Page Type Detection ──

PAGE_TYPE_PATTERNS: Dict[str, List[str]] = {
    "video": ["youtube.com", "youtu.be", "vimeo.com", "twitch.tv"],
    "github": ["github.com", "gitlab.com", "bitbucket.org"],
    "documentation": ["docs.", "/docs/", "/documentation/", "/api/", "readthedocs", "mdn"],
    "article": ["medium.com", "dev.to", "hashnode.com", "wikipedia.org", "news.", "blog."],
    "pdf": [".pdf"],
    "coding": ["stackoverflow.com", "codepen.io", "codesandbox.io", "replit.com", "codewars.com"],
    "education": ["coursera.org", "udemy.com", "edx.org", "khanacademy.org", "udacity.com"],
}

CONTENT_KEYWORDS: Dict[str, List[str]] = {
    "tutorial": ["tutorial", "guide", "how to", "getting started", "walkthrough", "learn"],
    "api_ref": ["api reference", "api documentation", "sdk", "endpoint", "rest api"],
    "research_paper": ["arxiv", "research paper", "journal", "doi.org", "ieee", "acm"],
    "news": ["breaking", "news", "update", "announced", "released"],
}


# ── Intent Classification Prompt ──

INTENT_CLASSIFICATION_PROMPT = """You are an intent classification system for an AI browser assistant. Analyze the user's message and current browser context to determine what they want to do.

Classify the intent into ONE of these categories:
- summarize: The user wants to summarize, get an overview, or understand the gist of content
- research: The user wants deep research, investigation, comparing sources, or finding information
- coding: The user wants help with code, debugging, code review, or programming concepts
- lecture: The user wants educational explanation, concept deep-dive, or teaching
- explain: The user wants something explained in simple terms
- compare: The user wants to compare two or more things
- analyze_code: The user wants code analyzed for bugs, patterns, or architecture
- debug: The user wants help debugging an issue
- note_taking: The user wants to save notes, capture content, or organize information
- tool_execution: The user wants a specific action performed (calendar, search, etc.)
- transcript_analysis: The user wants YouTube/video transcript analysis
- resource_discovery: The user wants to find resources, tutorials, or learning materials
- productivity: The user wants to create reminders, manage tasks, or calendar events
- search: The user wants to search for something specific
- general_chat: General conversation or unclear intent

Respond with ONLY a JSON object (no markdown, no backticks):
{
    "intent": "<intent_type>",
    "confidence": 0.0-1.0,
    "suggested_agent": "<chat|research|coding|lecture|browser>",
    "suggested_workflow": "<quick_answer|deep_research|code_review|tutorial|page_summary|comparison|brainstorm|transcript|note>",
    "suggested_tools": ["<tool_name>", ...],
    "reasoning": "<one sentence explaining why>"
}

Tools available: web_search, summarizer, notes, youtube_transcript, pdf_reader, github_analyzer, calendar, documentation_parser, browser_control

Consider the page context (URL, title, content type) when classifying:
- GitHub pages → likely coding/review intent
- YouTube → likely transcript/summary intent
- Documentation sites → likely tutorial/explain intent
- Articles → likely summarize/research intent
- PDF files → likely summarize/extract intent"""


class IntentResult:
    """Result of intent classification."""
    def __init__(
        self,
        intent: IntentType,
        confidence: float,
        agent: AgentType,
        workflow: WorkflowType,
        tools: List[str],
        reasoning: str,
    ):
        self.intent = intent
        self.confidence = confidence
        self.agent = agent
        self.workflow = workflow
        self.tools = tools
        self.reasoning = reasoning

    def __repr__(self) -> str:
        return f"Intent({self.intent.value}, agent={self.agent.value}, workflow={self.workflow.value})"


class IntentClassifier:
    """AI-powered intent classification system.

    Analyzes user messages and page context to determine the best
    agent, tools, and workflow for handling a request.
    """

    def __init__(self):
        self.llm = LLMService()

    async def classify(
        self,
        message: str,
        page_url: str = "",
        page_title: str = "",
        page_content: str = "",
        selected_text: str = "",
        content_type: str = "",
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ) -> IntentResult:
        """Classify user intent based on message + context.

        Uses the LLM to analyze the full context and determine
        the best routing decision. Falls back to rule-based if LLM fails.
        """
        # Build context for the classifier
        context = self._build_context(
            message=message,
            page_url=page_url,
            page_title=page_title,
            page_content=page_content,
            selected_text=selected_text,
            content_type=content_type,
        )

        # Try LLM-based classification first
        try:
            result = await self._llm_classify(message, context)
            if result and result.confidence > 0.4:
                return result
        except Exception:
            pass

        # Fallback to rule-based classification
        return self._rule_based_classify(
            message=message,
            page_url=page_url,
            page_title=page_title,
            page_content=page_content,
            selected_text=selected_text,
            content_type=content_type,
        )

    def _build_context(
        self,
        message: str,
        page_url: str,
        page_title: str,
        page_content: str,
        selected_text: str,
        content_type: str,
    ) -> Dict[str, Any]:
        """Build structured context for the classifier."""
        page_type = self._detect_page_type(page_url, page_title, content_type)
        content_category = self._detect_content_category(page_url, page_title, page_content)

        return {
            "page_type": page_type,
            "content_category": content_category,
            "has_page_content": bool(page_content and len(page_content) > 50),
            "has_selected_text": bool(selected_text),
            "selected_text_length": len(selected_text) if selected_text else 0,
            "is_youtube": "youtube.com" in page_url or "youtu.be" in page_url,
            "is_github": "github.com" in page_url,
            "is_docs": any(d in page_url for d in ["docs.", "/docs/", "/documentation/"]),
        }

    def _detect_page_type(
        self, url: str, title: str, content_type: str
    ) -> str:
        """Detect the type of page from URL and title."""
        url_lower = url.lower()
        title_lower = title.lower()
        combined = url_lower + " " + title_lower

        if content_type and content_type != "other":
            return content_type

        for page_type, patterns in PAGE_TYPE_PATTERNS.items():
            if any(p in combined for p in patterns):
                return page_type

        return "webpage"

    def _detect_content_category(
        self, url: str, title: str, content: str
    ) -> str:
        """Detect content category from URL, title, and content preview."""
        combined = (url + " " + title + " " + content[:200]).lower()
        for category, keywords in CONTENT_KEYWORDS.items():
            if any(k in combined for k in keywords):
                return category
        return "general"

    async def _llm_classify(
        self, message: str, context: Dict[str, Any]
    ) -> Optional[IntentResult]:
        """Use LLM to classify intent."""
        prompt = self._build_classification_prompt(message, context)

        response = await self.llm.generate(
            [{"role": "user", "content": prompt}],
            system_prompt=INTENT_CLASSIFICATION_PROMPT,
        )

        return self._parse_llm_response(response)

    def _build_classification_prompt(
        self, message: str, context: Dict[str, Any]
    ) -> str:
        """Build the classification prompt with full context."""
        parts = [f"User message: {message}", ""]

        if context.get("page_type") and context["page_type"] != "webpage":
            parts.append(f"Page type detected: {context['page_type']}")

        if context.get("content_category") and context["content_category"] != "general":
            parts.append(f"Content category: {context['content_category']}")

        if context.get("has_page_content"):
            parts.append("User has page content available (not shown for brevity)")

        if context.get("has_selected_text"):
            parts.append(
                f"User has selected text ({context['selected_text_length']} chars)"
            )

        if context.get("is_youtube"):
            parts.append("User is on YouTube — likely video/transcript related")

        if context.get("is_github"):
            parts.append("User is on GitHub — likely code/repository related")

        if context.get("is_docs"):
            parts.append("User is on documentation site — likely learning/reference related")

        return "\n".join(parts)

    def _parse_llm_response(self, response: str) -> Optional[IntentResult]:
        """Parse the LLM JSON response into an IntentResult."""
        import json
        import re

        # Try to extract JSON from the response
        json_match = re.search(r'\{[^{}]*\}', response, re.DOTALL)
        if not json_match:
            return None

        try:
            data = json.loads(json_match.group())

            intent_str = data.get("intent", "general_chat")
            confidence = float(data.get("confidence", 0.5))
            agent_str = data.get("suggested_agent", "chat")
            workflow_str = data.get("suggested_workflow", "quick_answer")
            tools = data.get("suggested_tools", [])
            reasoning = data.get("reasoning", "")

            # Validate enums
            try:
                intent = IntentType(intent_str)
            except ValueError:
                intent = IntentType.GENERAL_CHAT

            try:
                agent = AgentType(agent_str)
            except ValueError:
                agent = AgentType.CHAT

            try:
                workflow = WorkflowType(workflow_str)
            except ValueError:
                workflow = WorkflowType.QUICK_ANSWER

            return IntentResult(
                intent=intent,
                confidence=confidence,
                agent=agent,
                workflow=workflow,
                tools=tools,
                reasoning=reasoning,
            )
        except (json.JSONDecodeError, ValueError, KeyError):
            return None

    def _rule_based_classify(
        self,
        message: str,
        page_url: str = "",
        page_title: str = "",
        page_content: str = "",
        selected_text: str = "",
        content_type: str = "",
    ) -> IntentResult:
        """Fallback rule-based intent classification when LLM is unavailable."""
        msg_lower = message.lower()
        url_lower = page_url.lower()
        has_content = bool(page_content and len(page_content) > 50)
        has_selection = bool(selected_text)

        # Page summary requests
        if has_content and any(kw in msg_lower for kw in [
            "summarize", "summary", "summarise", "overview of this",
            "what is this page", "what's this about", "tl;dr", "tldr",
        ]):
            return IntentResult(
                intent=IntentType.SUMMARIZE,
                confidence=0.85,
                agent=AgentType.BROWSER,
                workflow=WorkflowType.PAGE_SUMMARY,
                tools=["summarizer"],
                reasoning="User wants to summarize the current page content",
            )

        # YouTube/transcript
        if "youtube.com" in url_lower or "youtu.be" in url_lower:
            if any(kw in msg_lower for kw in ["transcript", "summary", "notes", "key points"]):
                return IntentResult(
                    intent=IntentType.TRANSCRIPT_ANALYSIS,
                    confidence=0.9,
                    agent=AgentType.LECTURE,
                    workflow=WorkflowType.TRANSCRIPT,
                    tools=["youtube_transcript", "summarizer"],
                    reasoning="User is on YouTube and wants transcript analysis",
                )

        # GitHub/code
        if "github.com" in url_lower:
            return IntentResult(
                intent=IntentType.CODING,
                confidence=0.8,
                agent=AgentType.CODING,
                workflow=WorkflowType.CODE_REVIEW,
                tools=["github_analyzer"],
                reasoning="User is on GitHub — routing to coding agent",
            )

        # Coding keywords
        if any(kw in msg_lower for kw in [
            "code", "function", "bug", "debug", "syntax", "error",
            "refactor", "api", "implement", "class", "component",
        ]):
            return IntentResult(
                intent=IntentType.CODING,
                confidence=0.75,
                agent=AgentType.CODING,
                workflow=WorkflowType.QUICK_ANSWER,
                tools=["github_analyzer", "web_search"],
                reasoning="Message contains coding-related keywords",
            )

        # Research keywords
        if any(kw in msg_lower for kw in [
            "research", "investigate", "compare", "vs ",
            "find information", "look up", "what is the difference",
            "analyze", "find out about",
        ]):
            return IntentResult(
                intent=IntentType.RESEARCH,
                confidence=0.8,
                agent=AgentType.RESEARCH,
                workflow=WorkflowType.DEEP_RESEARCH,
                tools=["web_search", "summarizer"],
                reasoning="Message indicates research intent",
            )

        # Comparison
        if any(kw in msg_lower for kw in [" vs ", "versus", "compare", "difference between"]):
            return IntentResult(
                intent=IntentType.COMPARE,
                confidence=0.85,
                agent=AgentType.RESEARCH,
                workflow=WorkflowType.COMPARISON,
                tools=["web_search"],
                reasoning="User wants to compare two or more things",
            )

        # Lecture/explain
        if any(kw in msg_lower for kw in [
            "explain", "teach me", "what is", "how does", "define",
            "understand", "concept", "tutorial", "learn",
        ]):
            return IntentResult(
                intent=IntentType.LECTURE,
                confidence=0.7,
                agent=AgentType.LECTURE,
                workflow=WorkflowType.TUTORIAL,
                tools=[],
                reasoning="User wants educational explanation",
            )

        # Notes
        if any(kw in msg_lower for kw in [
            "save note", "create note", "take notes", "remember this",
            "note this", "save this",
        ]):
            return IntentResult(
                intent=IntentType.NOTE_TAKING,
                confidence=0.85,
                agent=AgentType.CHAT,
                workflow=WorkflowType.NOTE,
                tools=["notes"],
                reasoning="User wants to save a note",
            )

        # General chat — return as chat intent
        return IntentResult(
            intent=IntentType.GENERAL_CHAT,
            confidence=0.5,
            agent=AgentType.CHAT,
            workflow=WorkflowType.QUICK_ANSWER,
            tools=[],
            reasoning="General conversation — routing to chat agent",
        )
