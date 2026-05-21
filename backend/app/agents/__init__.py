"""AI Agent system with LangGraph orchestration.

Provides a modular agent system with:
- LangGraph-based workflow orchestration
- Specialized agents for different modes
- Automatic tool execution planning
- Streaming response support
"""
from app.agents.planner import PlannerAgent
from app.agents.researcher import ResearchAgent
from app.agents.lecturer import LectureAgent
from app.agents.coder import CodingAgent
from app.agents.browser import BrowserAgent
from app.agents.graph import AgentGraph

__all__ = [
    "PlannerAgent",
    "ResearchAgent",
    "LectureAgent",
    "CodingAgent",
    "BrowserAgent",
    "AgentGraph",
]
