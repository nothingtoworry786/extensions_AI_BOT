"""Planner Agent — orchestrates and routes requests to specialized agents.

Uses the IntentClassifier to automatically determine the best agent,
tools, and workflow based on the user's message and browser context.
No manual mode selection required.
"""

from typing import Any, Dict, List, Optional, Tuple
from app.tools.registry import ToolRegistry
from app.agents.llm import LLMService
from app.agents.intent_classifier import (
    IntentClassifier,
    IntentResult,
    IntentType,
    AgentType,
    WorkflowType,
)


class PlannerAgent:
    """Main orchestrator that routes user requests to specialized agents.

    Uses AI-powered intent classification to automatically determine:
    - What the user wants to do
    - Which agent should handle it
    - Which tools to use
    - What workflow to activate
    """

    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.llm = LLMService()
        self.intent_classifier = IntentClassifier()

    async def process(
        self,
        messages: List[Dict[str, str]],
        mode: str = "chat",
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[str, int, Optional[IntentResult]]:
        """Process user messages with automatic intent detection and routing.

        Returns:
            Tuple of (response_text, tokens_used, intent_result)
        """
        context = context or {}
        user_message = messages[-1]["content"] if messages else ""

        # Step 1: Classify intent
        intent_result = await self.intent_classifier.classify(
            message=user_message,
            page_url=context.get("url", ""),
            page_title=context.get("page_title", ""),
            page_content=context.get("page_content", ""),
            selected_text=context.get("selected_text", ""),
            content_type=context.get("page_type", ""),
            conversation_history=messages[:-1] if len(messages) > 1 else None,
        )

        # Step 2: Route to the appropriate agent based on intent
        agent = intent_result.agent if intent_result else AgentType.CHAT

        if agent == AgentType.RESEARCH:
            response, tokens = await self._route_to_research(user_message, context, intent_result)
        elif agent == AgentType.LECTURE:
            response, tokens = await self._route_to_lecture(user_message, context, intent_result)
        elif agent == AgentType.CODING:
            response, tokens = await self._route_to_coding(user_message, context, intent_result)
        elif agent == AgentType.BROWSER:
            response, tokens = await self._route_to_browser(user_message, context, intent_result)
        else:
            response, tokens = await self._route_to_chat(messages, context, intent_result)

        return response, tokens, intent_result

    def _get_agent_system_prompt(self, intent: Optional[IntentResult]) -> str:
        """Build a system prompt based on detected intent."""
        if not intent:
            return self._base_system_prompt()

        intent_prompts = {
            IntentType.SUMMARIZE: (
                "You are summarizing content for the user. Be concise and structured.\n\n"
                "Structure your response:\n"
                "## 📋 Summary\n"
                "2-3 sentence overview\n\n"
                "## 🔑 Key Points\n"
                "Bullet list of main takeaways\n\n"
                "## 💡 Insights\n"
                "Notable observations\n"
            ),
            IntentType.RESEARCH: (
                "You are conducting research. Be thorough and analytical.\n\n"
                "Structure your response:\n"
                "## 🔍 Overview\n"
                "Brief summary of what you found\n\n"
                "## 📋 Findings\n"
                "Organized by theme with bullet points\n\n"
                "## 💡 Analysis\n"
                "Connect the dots and identify patterns\n\n"
                "## 🎯 Key Takeaways\n"
                "Top 3-5 most important points\n"
            ),
            IntentType.CODING: (
                "You are helping with code. Provide clear, runnable solutions.\n\n"
                "Structure your response:\n"
                "## 💻 Solution\n"
                "Direct answer or code\n\n"
                "## 🔍 Explanation\n"
                "How it works\n\n"
                "## 📋 Key Points\n"
                "Edge cases and alternatives\n"
            ),
            IntentType.LECTURE: (
                "You are an expert educator. Explain concepts clearly.\n\n"
                "Structure your response:\n"
                "## 📚 Concept\n"
                "Simple definition\n\n"
                "## 🔬 Deep Dive\n"
                "Detailed explanation with examples\n\n"
                "## 🎯 Key Takeaways\n"
                "What to remember\n"
            ),
            IntentType.EXPLAIN: (
                "You are explaining a concept. Be clear and use analogies.\n\n"
                "Structure:\n"
                "## 💡 Simple Explanation\n"
                "In plain language\n\n"
                "## 🔍 Deeper Look\n"
                "More detail if needed\n\n"
                "## 📖 Example\n"
                "Real-world analogy or example\n"
            ),
            IntentType.COMPARE: (
                "You are comparing options. Be balanced and structured.\n\n"
                "Structure:\n"
                "## 📊 Overview\n"
                "What each option is\n\n"
                "## ⚖️ Comparison\n"
                "Side-by-side breakdown with bullet points\n\n"
                "## 🎯 Recommendation\n"
                "Which to choose and why\n"
            ),
            IntentType.TRANSCRIPT_ANALYSIS: (
                "You are analyzing video/transcript content.\n\n"
                "Structure:\n"
                "## 🎬 Video Summary\n"
                "Topic and purpose\n\n"
                "## 📝 Key Points\n"
                "Main ideas discussed\n\n"
                "## ⏱️ Highlights\n"
                "Important moments or quotes\n\n"
                "## 💭 Key Takeaways\n"
                "What to remember\n"
            ),
            IntentType.NOTE_TAKING: (
                "You are helping the user save and organize notes.\n"
                "Extract the key information and offer to save it as a note.\n"
                "Format the note content clearly with a title and bullet points.\n"
            ),
            IntentType.SEARCH: (
                "You are helping the user find information.\n"
                "Structure your findings clearly with sources.\n"
            ),
            IntentType.RESOURCE_DISCOVERY: (
                "You are finding learning resources and recommendations.\n"
                "Structure by category or relevance.\n"
                "Include why each resource is valuable.\n"
            ),
        }

        base = self._base_system_prompt()
        intent_prompt = intent_prompts.get(intent.intent, "")

        if intent_prompt:
            return f"{base}\n\n{intent_prompt}"

        return base

    def _base_system_prompt(self) -> str:
        return (
            "You are Jarvis, an autonomous AI research assistant inside a Chrome browser extension. "
            "You intelligently determine what the user needs and respond accordingly.\n\n"
            "Guidelines:\n"
            "- Be concise, accurate, and genuinely helpful\n"
            "- Use markdown formatting with emoji headers for scannability\n"
            "- Bold key terms and numbers\n"
            "- When analyzing something, structure it: Overview → Details → Takeaways\n"
            "- Be conversational but professional\n"
            "- If the user asks about the current page, use the provided context\n"
            "- If you execute tools, summarize the results naturally\n"
        )

    def _build_context_block(self, context: Dict[str, Any], intent: Optional[IntentResult]) -> str:
        """Build a context block to append to messages."""
        parts = []

        page_content = context.get("page_content", "")
        url = context.get("url", "")
        page_title = context.get("page_title", "")
        selected_text = context.get("selected_text", "")
        tool_results = context.get("tool_results", "")

        if url or page_content:
            parts.append("\n\n---\n**Browser Context:**")
            if url:
                parts.append(f"- URL: {url}")
            if page_title:
                parts.append(f"- Page: {page_title}")
            if page_content:
                preview = page_content[:1500]
                parts.append(f"- Content preview: {preview}")
            if selected_text:
                parts.append(f"- Selected text: {selected_text[:500]}")

        if tool_results:
            parts.append(f"\n**Tool Results:**\n{tool_results[:1000]}")

        if intent:
            parts.append(f"\n*Detected: {intent.intent.value} mode*")

        return "\n".join(parts)

    async def _route_to_chat(
        self,
        messages: List[Dict[str, str]],
        context: Dict[str, Any],
        intent: Optional[IntentResult],
    ) -> Tuple[str, int]:
        """Route to general chat with context-aware prompting."""
        system_prompt = self._get_agent_system_prompt(intent)
        context_block = self._build_context_block(context, intent)

        # Clone messages and append context
        chat_messages = list(messages)
        if context_block:
            chat_messages.append({"role": "system", "content": context_block})

        response = await self.llm.generate(chat_messages, system_prompt=system_prompt)
        tokens_used = len(response.split())
        return response, tokens_used

    async def _route_to_research(
        self,
        message: str,
        context: Dict[str, Any],
        intent: Optional[IntentResult],
    ) -> Tuple[str, int]:
        """Route to research mode with automatic tool execution."""
        from app.agents.researcher import ResearchAgent

        researcher = ResearchAgent()
        response, tokens = await researcher.process(message, context)
        return response, tokens

    async def _route_to_lecture(
        self,
        message: str,
        context: Dict[str, Any],
        intent: Optional[IntentResult],
    ) -> Tuple[str, int]:
        """Route to lecture/education mode."""
        system_prompt = self._get_agent_system_prompt(intent)

        # Check if we should fetch a transcript
        url = context.get("url", "")
        tool_results = ""

        if "youtube.com" in url or "youtu.be" in url:
            transcript_tool = self.tool_registry.get_tool("youtube_transcript")
            if transcript_tool:
                try:
                    result = await transcript_tool.execute(video_url=url)
                    if result and result.get("transcript"):
                        transcript = result["transcript"][:3000]
                        tool_results = f"\n\nVideo transcript excerpt:\n{transcript}"
                except Exception:
                    pass

        chat_messages = [{"role": "user", "content": message}]
        if tool_results:
            chat_messages.append({"role": "system", "content": tool_results})

        response = await self.llm.generate(chat_messages, system_prompt=system_prompt)
        tokens_used = len(response.split())
        return response, tokens

    async def _route_to_coding(
        self,
        message: str,
        context: Dict[str, Any],
        intent: Optional[IntentResult],
    ) -> Tuple[str, int]:
        """Route to coding mode with context."""
        system_prompt = self._get_agent_system_prompt(intent)
        context_block = self._build_context_block(context, intent)

        chat_messages = [{"role": "user", "content": message}]
        if context_block:
            chat_messages.append({"role": "system", "content": context_block})

        response = await self.llm.generate(chat_messages, system_prompt=system_prompt)
        tokens_used = len(response.split())
        return response, tokens

    async def _route_to_browser(
        self,
        message: str,
        context: Dict[str, Any],
        intent: Optional[IntentResult],
    ) -> Tuple[str, int]:
        """Route to browser/page analysis mode."""
        system_prompt = (
            "You are analyzing web content. Be concise and insightful.\n\n"
            "Structure your analysis:\n"
            "## 🌐 Page Overview\n"
            "2-3 sentence summary\n\n"
            "## 📋 Key Information\n"
            "Important details from the content\n\n"
            "## 💡 Insights\n"
            "Notable observations and takeaways\n"
        )

        page_content = context.get("page_content", "")[:3000]
        url = context.get("url", "")
        page_title = context.get("page_title", "")

        user_message = f"Page: {page_title or 'Untitled'}\nURL: {url}\n\nContent:\n{page_content}\n\nUser's request: {message}" if page_content else message

        chat_messages = [{"role": "user", "content": user_message}]
        response = await self.llm.generate(chat_messages, system_prompt=system_prompt)
        tokens_used = len(response.split())
        return response, tokens
