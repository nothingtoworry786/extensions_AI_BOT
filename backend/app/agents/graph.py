"""Agent Graph — Autonomous agent orchestration layer.

Routes requests through specialized agents using AI-powered intent detection.
No manual mode selection required — the system automatically determines
the best agent, tools, and workflow for each request.
"""

from typing import Any, Dict, List, Optional, TypedDict
import json

from app.agents.llm import LLMService
from app.agents.planner import PlannerAgent
from app.agents.researcher import ResearchAgent
from app.agents.lecturer import LectureAgent
from app.agents.coder import CodingAgent
from app.agents.browser import BrowserAgent
from app.tools.registry import ToolRegistry
from app.agents.intent_classifier import (
    IntentClassifier,
    IntentResult,
    AgentType,
    WorkflowType,
)


# ── State Definition ──

class AgentState(TypedDict):
    """State passed through the agent workflow."""
    messages: List[Dict[str, str]]
    context: Dict[str, Any]
    response: str
    tokens_used: int
    tool_calls: List[Dict[str, Any]]
    tool_results: List[Dict[str, Any]]
    error: Optional[str]
    completed: bool
    # New autonomous fields
    detected_intent: Optional[Dict[str, Any]]
    detected_agent: Optional[str]
    detected_workflow: Optional[str]


# ── Agent Graph ──

class AgentGraph:
    """Autonomous agent orchestration workflow.

    Automatically determines the best agent and tools for each request
    using AI-powered intent classification. No manual mode required.
    """

    def __init__(self):
        self.llm = LLMService()
        self.tool_registry = ToolRegistry()
        self.intent_classifier = IntentClassifier()
        self.planner = PlannerAgent()
        self.researcher = ResearchAgent()
        self.lecturer = LectureAgent()
        self.coder = CodingAgent()
        self.browser = BrowserAgent()

    async def run(
        self,
        messages: List[Dict[str, str]],
        mode: str = "chat",
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute the agent workflow with automatic intent detection.

        Args:
            messages: Conversation history
            mode: Legacy mode param (ignored — auto-detected from intent)
            context: Page context (URL, content, selected text, etc.)

        Returns:
            Dict with response, tokens_used, detected_intent, etc.
        """
        context = context or {}
        state: AgentState = {
            "messages": messages,
            "context": context,
            "response": "",
            "tokens_used": 0,
            "tool_calls": [],
            "tool_results": [],
            "error": None,
            "completed": False,
            "detected_intent": None,
            "detected_agent": None,
            "detected_workflow": None,
        }

        try:
            # Step 1: Classify intent from message + context
            user_message = messages[-1]["content"] if messages else ""
            intent_result = await self.intent_classifier.classify(
                message=user_message,
                page_url=context.get("url", ""),
                page_title=context.get("page_title", ""),
                page_content=context.get("page_content", ""),
                selected_text=context.get("selected_text", ""),
                content_type=context.get("page_type", ""),
                conversation_history=messages[:-1] if len(messages) > 1 else None,
            )

            # Store detected intent in state
            state["detected_intent"] = {
                "intent": intent_result.intent.value if intent_result else "general_chat",
                "confidence": intent_result.confidence if intent_result else 0.5,
                "reasoning": intent_result.reasoning if intent_result else "",
            }
            state["detected_agent"] = intent_result.agent.value if intent_result else "chat"
            state["detected_workflow"] = intent_result.workflow.value if intent_result else "quick_answer"

            # Step 2: Plan and execute tools based on intent
            tools_to_execute = self._plan_tools_from_intent(intent_result, context)

            for tool_call in tools_to_execute:
                tool_name = tool_call.get("tool")
                tool_params = tool_call.get("params", {})

                try:
                    result = await self.tool_registry.execute(tool_name, **tool_params)
                    state["tool_calls"].append(tool_call)
                    state["tool_results"].append({
                        "tool": tool_name,
                        "result": result,
                    })
                    state["tokens_used"] += 30
                except ValueError:
                    pass
                except Exception as e:
                    state["tool_results"].append({
                        "tool": tool_name,
                        "error": str(e),
                    })

            # Step 3: Add tool results to context
            if state["tool_results"]:
                tool_context = "\n\n**Tool Results:**\n"
                for tr in state["tool_results"]:
                    result_str = json.dumps(tr.get("result", {}), default=str)[:800]
                    if tr.get("error"):
                        tool_context += f"\n- [{tr['tool']}] Error: {tr['error']}"
                    else:
                        tool_context += f"\n- [{tr['tool']}]: {result_str}"
                context["tool_results"] = tool_context

            # Step 4: Route to the appropriate agent
            agent = intent_result.agent if intent_result else AgentType.CHAT

            if agent == AgentType.RESEARCH:
                response, tokens = await self._run_research_agent(messages, context, intent_result)
            elif agent == AgentType.LECTURE:
                response, tokens = await self._run_lecture_agent(messages, context, intent_result)
            elif agent == AgentType.CODING:
                response, tokens = await self._run_coding_agent(messages, context, intent_result)
            elif agent == AgentType.BROWSER:
                response, tokens = await self._run_browser_agent(messages, context, intent_result)
            else:
                response, tokens = await self._run_chat_agent(messages, context, intent_result)

            state["response"] = response
            state["tokens_used"] += tokens
            state["completed"] = True

        except Exception as e:
            state["error"] = str(e)
            state["response"] = (
                f"I ran into an issue: {str(e)}\n\n"
                "Could you try rephrasing your request? I'm here to help!"
            )
            state["completed"] = True

        return state

    async def run_with_tools(
        self,
        messages: List[Dict[str, str]],
        mode: str = "chat",
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Alias for run() — maintained for backwards compatibility."""
        return await self.run(messages=messages, mode=mode, context=context)

    def _plan_tools_from_intent(
        self,
        intent: Optional[IntentResult],
        context: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Plan tool execution based on detected intent and context."""
        tools_to_execute = []
        tools = self.tool_registry.list_tools()
        tool_names = [t.name for t in tools]

        if not intent:
            return tools_to_execute

        intent_type = intent.intent.value if intent else ""
        page_url = context.get("url", "")
        page_content = context.get("page_content", "")
        has_page_content = bool(page_content and len(page_content) > 50)

        # Use suggested tools from intent classifier
        for suggested_tool in intent.tools:
            if suggested_tool in tool_names:
                params = self._get_tool_params(suggested_tool, intent, context)
                tools_to_execute.append({
                    "tool": suggested_tool,
                    "params": params,
                })

        # Intent-specific tool planning
        if intent_type in ("summarize", "page_summary") and has_page_content:
            if "summarizer" in tool_names and "summarizer" not in intent.tools:
                tools_to_execute.append({
                    "tool": "summarizer",
                    "params": {"content": page_content[:5000], "format": "bullets"},
                })

        elif intent_type == "transcript_analysis" and ("youtube.com" in page_url or "youtu.be" in page_url):
            if "youtube_transcript" in tool_names and "youtube_transcript" not in intent.tools:
                tools_to_execute.append({
                    "tool": "youtube_transcript",
                    "params": {"video_url": page_url},
                })

        elif intent_type in ("research", "compare", "search", "resource_discovery"):
            if "web_search" in tool_names and "web_search" not in intent.tools:
                tools_to_execute.append({
                    "tool": "web_search",
                    "params": {"query": context.get("message", ""), "num_results": 5},
                })

        elif intent_type == "analyze_code" and "github.com" in page_url:
            if "github_analyzer" in tool_names and "github_analyzer" not in intent.tools:
                tools_to_execute.append({
                    "tool": "github_analyzer",
                    "params": {"repo_url": page_url, "action": "info"},
                })

        return tools_to_execute

    def _get_tool_params(
        self,
        tool_name: str,
        intent: IntentResult,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Build appropriate parameters for a tool based on context."""
        params: Dict[str, Any] = {}

        if tool_name == "web_search":
            params["query"] = context.get("message", "")
            params["num_results"] = 5

        elif tool_name == "summarizer":
            content = context.get("page_content", "")
            params["content"] = content[:5000] if content else context.get("message", "")
            params["format"] = "bullets"

        elif tool_name == "youtube_transcript":
            params["video_url"] = context.get("url", "")

        elif tool_name == "github_analyzer":
            params["repo_url"] = context.get("url", "")
            params["action"] = "info"

        elif tool_name == "notes":
            params["action"] = "create"
            params["content"] = context.get("message", "")

        return params

    async def _run_chat_agent(
        self,
        messages: List[Dict[str, str]],
        context: Dict[str, Any],
        intent: Optional[IntentResult] = None,
    ) -> tuple[str, int]:
        """Run the general chat agent with intent-aware prompting."""
        return await self.planner._route_to_chat(messages, context, intent)

    async def _run_research_agent(
        self,
        messages: List[Dict[str, str]],
        context: Dict[str, Any],
        intent: Optional[IntentResult] = None,
    ) -> tuple[str, int]:
        """Run the research agent."""
        user_message = messages[-1]["content"] if messages else ""
        return await self.researcher.process(user_message, context)

    async def _run_lecture_agent(
        self,
        messages: List[Dict[str, str]],
        context: Dict[str, Any],
        intent: Optional[IntentResult] = None,
    ) -> tuple[str, int]:
        """Run the lecture agent."""
        user_message = messages[-1]["content"] if messages else ""
        return await self.lecturer.process(user_message, context)

    async def _run_coding_agent(
        self,
        messages: List[Dict[str, str]],
        context: Dict[str, Any],
        intent: Optional[IntentResult] = None,
    ) -> tuple[str, int]:
        """Run the coding agent."""
        user_message = messages[-1]["content"] if messages else ""
        return await self.coder.process(user_message, context)

    async def _run_browser_agent(
        self,
        messages: List[Dict[str, str]],
        context: Dict[str, Any],
        intent: Optional[IntentResult] = None,
    ) -> tuple[str, int]:
        """Run the browser/page analysis agent."""
        user_message = messages[-1]["content"] if messages else ""
        return await self.browser.process(user_message, context)
