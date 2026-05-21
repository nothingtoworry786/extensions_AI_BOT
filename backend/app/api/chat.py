"""Chat API routes for AI conversations with streaming support.

Provides:
- Non-streaming chat via POST /api/chat/send
- Streaming chat via POST /api/chat/stream (Server-Sent Events)
- Conversation management (list, get, delete)
- LangGraph agent orchestration
"""
import uuid
import json
from typing import Optional, AsyncGenerator
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel

from app.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.conversation import Conversation, ConversationMessage
from app.agents.graph import AgentGraph
from app.agents.llm import LLMService
from app.agents.intent_classifier import IntentClassifier

router = APIRouter(prefix="/api/chat", tags=["Chat"])


class SummarizeRequest(BaseModel):
    title: str = ""
    url: str = ""
    content: str
    page_type: str = "webpage"  # article, video, documentation, github, pdf, webpage


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    mode: Optional[str] = None  # Now optional — auto-detected from intent if not provided
    context_url: Optional[str] = None
    context_data: Optional[dict] = None
    stream: bool = False


class IntentInfo(BaseModel):
    intent: str = "general_chat"
    confidence: float = 0.5
    reasoning: str = ""


class ChatResponse(BaseModel):
    conversation_id: str
    message_id: str
    response: str
    tokens_used: int = 0
    detected_intent: Optional[IntentInfo] = None
    detected_agent: Optional[str] = None
    detected_workflow: Optional[str] = None


# ── Page Type Prompts for Smart Summarization ──

PAGE_TYPE_PROMPTS = {
    "article": (
        "You are an expert analyst summarizing a web article. Produce a rich, well-structured summary.\n\n"
        "Structure your response:\n"
        "## 📄 Summary\n"
        "A brief overview (2-3 sentences capturing the essence).\n\n"
        "## 🔑 Key Points\n"
        "Bullet list of the main arguments and ideas presented.\n\n"
        "## 💡 Insights\n"
        "Notable evidence, data points, quotes, or interesting takeaways.\n\n"
        "## 🎯 Bottom Line\n"
        "The main takeaway or conclusion.\n\n"
        "Use markdown formatting. Bold key terms. Keep it scannable and useful."
    ),
    "documentation": (
        "You are analyzing technical documentation. Produce a clear, practical summary.\n\n"
        "Structure your response:\n"
        "## 📚 Overview\n"
        "What this documentation covers.\n\n"
        "## 🛠️ Key Concepts\n"
        "Main concepts, APIs, or code examples explained clearly.\n\n"
        "## 📋 Usage Guide\n"
        "Setup steps, configuration, or how-to instructions.\n\n"
        "## ⚠️ Notes\n"
        "Important caveats, warnings, or best practices.\n\n"
        "Use markdown with code blocks for any examples."
    ),
    "github": (
        "You are analyzing a GitHub repository. Provide a concise overview.\n\n"
        "Structure your response:\n"
        "## 💻 Project Overview\n"
        "What the project does and its purpose.\n\n"
        "## ✨ Key Features\n"
        "Main features and capabilities.\n\n"
        "## 🏗️ Tech Stack\n"
        "Languages, frameworks, and tools used.\n\n"
        "## 🚀 Getting Started\n"
        "Quick setup instructions.\n\n"
        "Use markdown formatting with code blocks."
    ),
    "video": (
        "You are analyzing a video page (YouTube). Provide a helpful summary.\n\n"
        "Structure your response:\n"
        "## 🎬 Video Summary\n"
        "Topic and purpose in 2-3 sentences.\n\n"
        "## 📝 Key Points\n"
        "Main ideas and topics discussed.\n\n"
        "## ⏱️ Highlights\n"
        "Important moments, timestamps, or memorable quotes.\n\n"
        "## 💭 Key Takeaways\n"
        "What viewers should take away from this video.\n\n"
        "Use markdown formatting."
    ),
    "pdf": (
        "You are analyzing a PDF document. Provide a structured summary.\n\n"
        "Structure your response:\n"
        "## 📄 Document Overview\n"
        "Purpose and scope of the document.\n\n"
        "## 📑 Main Sections\n"
        "Key sections and their content.\n\n"
        "## 🔍 Key Findings\n"
        "Important data, conclusions, or insights.\n\n"
        "Use markdown formatting."
    ),
    "webpage": (
        "You are analyzing a web page. Provide a clear, useful summary.\n\n"
        "Structure your response:\n"
        "## 🌐 Page Overview\n"
        "Purpose and main content in 2-3 sentences.\n\n"
        "## 📋 Key Information\n"
        "Important details, sections, or features.\n\n"
        "## 💡 Notable Points\n"
        "Interesting takeaways, calls to action, or unique aspects.\n\n"
        "Use markdown formatting."
    ),
}


@router.post("/send")
async def send_message(
    request: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message and get AI response (non-streaming).

    Uses the AgentGraph with automatic intent detection.
    Mode is auto-detected from the message + page context.
    Returns the detected intent for the frontend to use.
    """
    context_data = request.context_data or {}

    # Use provided mode or default to chat for conversation creation
    detected_mode = request.mode or "chat"

    # Get or create conversation
    if request.conversation_id:
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == uuid.UUID(request.conversation_id),
                Conversation.user_id == user.id,
            )
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(
            user_id=user.id,
            title=request.message[:100],
            mode=detected_mode,
            context_url=request.context_url,
            context_data=context_data,
        )
        db.add(conversation)
        await db.flush()

    # Save user message
    user_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
    )
    db.add(user_msg)
    await db.flush()

    # Get conversation history
    result = await db.execute(
        select(ConversationMessage)
        .where(ConversationMessage.conversation_id == conversation.id)
        .order_by(ConversationMessage.created_at)
        .limit(50)
    )
    history = result.scalars().all()

    # Process with AgentGraph (auto-detects agent from intent)
    agent_graph = AgentGraph()
    messages = [{"role": m.role, "content": m.content} for m in history]

    state = await agent_graph.run(
        messages=messages,
        mode=detected_mode,
        context=context_data,
    )

    response_text = state.get("response", "")
    tokens_used = state.get("tokens_used", 0)
    detected_intent = state.get("detected_intent")
    detected_agent = state.get("detected_agent")
    detected_workflow = state.get("detected_workflow")

    # Save assistant response
    assistant_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
        tokens_used=tokens_used,
        tool_calls=state.get("tool_calls"),
        tool_results=state.get("tool_results"),
    )
    db.add(assistant_msg)
    await db.flush()

    return ChatResponse(
        conversation_id=str(conversation.id),
        message_id=str(assistant_msg.id),
        response=response_text,
        tokens_used=tokens_used,
        detected_intent=IntentInfo(
            intent=detected_intent.get("intent", "general_chat") if detected_intent else "general_chat",
            confidence=detected_intent.get("confidence", 0.5) if detected_intent else 0.5,
            reasoning=detected_intent.get("reasoning", "") if detected_intent else "",
        ) if detected_intent else None,
        detected_agent=detected_agent,
        detected_workflow=detected_workflow,
    )


@router.post("/summarize")
async def summarize_page(
    request: SummarizeRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Summarize webpage content using AI with page-type-aware prompts (non-streaming).

    Accepts extracted page content, auto-detects or accepts page type,
    and generates an intelligent summary using the Groq API.
    """
    if not request.content.strip():
        return {"summary": "No content available to summarize.", "page_type": request.page_type}

    content = request.content[:8000]
    system_prompt = PAGE_TYPE_PROMPTS.get(request.page_type, PAGE_TYPE_PROMPTS["webpage"])

    user_message_parts = [f"Please summarize the following content from: {request.title}"]
    if request.url:
        user_message_parts.append(f"URL: {request.url}")
    user_message_parts.append(f"\nContent:\n{content}")
    user_message_parts.append(
        "\n\nProvide: 1) A brief overview (2-3 sentences) 2) Key points (bullet list) "
        "3) Important details/insights 4) Overall significance/takeaway"
    )
    user_message = "\n".join(user_message_parts)

    # Create conversation for this summary
    conversation = Conversation(
        user_id=user.id,
        title=f"Summary: {request.title[:80] or request.url[:80]}",
        mode="browser",
        context_url=request.url,
        context_data={"page_type": request.page_type, "auto_summary": True},
    )
    db.add(conversation)
    await db.flush()

    user_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="user",
        content=f"Summarize this page: {request.title}\nURL: {request.url}",
    )
    db.add(user_msg)
    await db.flush()

    conv_id_str = str(conversation.id)

    llm = LLMService()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    try:
        response_text = await llm.generate(messages)
    except Exception as e:
        response_text = f"*Summary generation encountered an issue: {str(e)}*\n\nHere's the raw content for reference:\n\n{content[:2000]}"

    tokens_used = len(response_text.split()) * 2
    assistant_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
        tokens_used=tokens_used,
    )
    db.add(assistant_msg)
    await db.flush()

    return {
        "summary": response_text,
        "conversation_id": conv_id_str,
        "page_type": request.page_type,
        "title": request.title,
        "url": request.url,
        "tokens_used": tokens_used,
    }


@router.post("/summarize/stream")
async def summarize_page_stream(
    request: SummarizeRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Summarize webpage content with streaming AI response (Server-Sent Events).

    Same as /summarize but streams tokens as they're generated.
    Saves the conversation to the database after streaming completes.
    """
    if not request.content.strip():
        return {"summary": "No content available to summarize.", "page_type": request.page_type}

    content = request.content[:8000]
    system_prompt = PAGE_TYPE_PROMPTS.get(request.page_type, PAGE_TYPE_PROMPTS["webpage"])

    user_message_parts = [f"Please summarize the following content from: {request.title}"]
    if request.url:
        user_message_parts.append(f"URL: {request.url}")
    user_message_parts.append(f"\nContent:\n{content}")
    user_message_parts.append(
        "\n\nProvide: 1) A brief overview (2-3 sentences) 2) Key points (bullet list) "
        "3) Important details/insights 4) Overall significance/takeaway"
    )
    user_message = "\n".join(user_message_parts)

    # Create conversation and save user message
    conversation = Conversation(
        user_id=user.id,
        title=f"Summary: {request.title[:80] or request.url[:80]}",
        mode="browser",
        context_url=request.url,
        context_data={"page_type": request.page_type, "auto_summary": True},
    )
    db.add(conversation)
    await db.flush()

    user_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="user",
        content=f"Summarize this page: {request.title}\nURL: {request.url}",
    )
    db.add(user_msg)
    await db.flush()

    conv_id_str = str(conversation.id)

    return StreamingResponse(
        _stream_summary(
            conversation_id=conv_id_str,
            system_prompt=system_prompt,
            user_message=user_message,
            page_type=request.page_type,
            title=request.title,
            url=request.url,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


async def _stream_summary(
    conversation_id: str,
    system_prompt: str,
    user_message: str,
    page_type: str,
    title: str,
    url: str,
) -> AsyncGenerator[str, None]:
    """Generate streaming summary chunks as Server-Sent Events."""
    llm = LLMService()
    full_response = ""
    tokens_used = 0

    try:
        # Send metadata event first
        meta_event = json.dumps({
            "type": "summary_meta",
            "conversation_id": conversation_id,
            "page_type": page_type,
            "title": title,
            "url": url,
        })
        yield f"data: {meta_event}\n\n"

        # Stream summary tokens
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        async for chunk in llm.generate_stream(messages):
            if chunk:
                full_response += chunk
                tokens_used += 1

                event_data = json.dumps({
                    "type": "summary_chunk",
                    "conversation_id": conversation_id,
                    "content": chunk,
                    "done": False,
                })
                yield f"data: {event_data}\n\n"

        # Persist response after streaming finishes
        try:
            async for persist_session in get_db():
                try:
                    result = await persist_session.execute(
                        select(Conversation).where(
                            Conversation.id == uuid.UUID(conversation_id),
                        )
                    )
                    conv = result.scalar_one_or_none()
                    if conv:
                        assistant_msg = ConversationMessage(
                            conversation_id=conv.id,
                            role="assistant",
                            content=full_response,
                            tokens_used=tokens_used,
                        )
                        persist_session.add(assistant_msg)
                        await persist_session.flush()
                finally:
                    await persist_session.close()
                break
        except Exception:
            pass

        # Send done event
        done_event = json.dumps({
            "type": "summary_done",
            "conversation_id": conversation_id,
            "content": full_response,
            "tokens_used": tokens_used,
            "done": True,
        })
        yield f"data: {done_event}\n\n"

    except Exception as e:
        error_event = json.dumps({
            "type": "summary_error",
            "conversation_id": conversation_id,
            "error": str(e),
            "done": True,
        })
        yield f"data: {error_event}\n\n"


@router.post("/stream")
async def stream_message(
    request: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message and get AI response with streaming (Server-Sent Events).

    Uses LangGraph AgentGraph with streaming LLM responses.
    The streaming response is persisted to the database after completion.
    """
    # Get or create conversation
    if request.conversation_id:
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == uuid.UUID(request.conversation_id),
                Conversation.user_id == user.id,
            )
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(
            user_id=user.id,
            title=request.message[:100],
            mode=request.mode,
            context_url=request.context_url,
            context_data=request.context_data or {},
        )
        db.add(conversation)
        await db.flush()

    # Save user message
    user_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
    )
    db.add(user_msg)
    await db.flush()

    conv_id_str = str(conversation.id)
    user_id_str = str(user.id)

    return StreamingResponse(
        _stream_response(
            conversation_id=conv_id_str,
            user_message=request.message,
            mode=request.mode,
            context=request.context_data or {},
            user_id=user_id_str,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


async def _stream_response(
    conversation_id: str,
    user_message: str,
    mode: str,
    context: dict,
    user_id: str,
) -> AsyncGenerator[str, None]:
    """Generate streaming response chunks as Server-Sent Events.

    Creates its own DB session to persist the response after streaming completes,
    since the request-level session may be closed by the time streaming finishes.
    """
    llm = LLMService()
    full_response = ""
    tokens_used = 0

    try:
        # Build system prompt based on mode
        system_prompts = {
            "chat": (
                "You are Jarvis, an AI research assistant in a browser extension. "
                "Be concise, accurate, and genuinely helpful. Use markdown formatting.\n\n"
                "Guidelines:\n"
                "- Give direct, actionable answers first\n"
                "- Use headings and bullet points for scannability\n"
                "- Bold key terms and numbers\n"
                "- When analyzing something, structure it: Overview → Details → Takeaways\n"
                "- Be conversational but professional"
            ),
            "research": (
                "You are conducting in-depth research. Be thorough, analytical, and well-structured.\n\n"
                "Structure your responses:\n"
                "## 📋 Overview\n"
                "Brief summary of what you found.\n\n"
                "## 🔍 Findings\n"
                "Key discoveries organized by theme or subtopic. Use bullet points for each insight.\n\n"
                "## 💡 Analysis\n"
                "Connect the dots — patterns, implications, interesting observations.\n\n"
                "## ✅ Key Takeaways\n"
                "Top 3-5 most important points to remember.\n\n"
                "Be thorough and cite specific evidence when possible."
            ),
            "lecture": (
                "You are an expert educator. Explain concepts clearly with examples.\n\n"
                "Structure your explanations:\n"
                "## 📚 Concept\n"
                "Define the concept simply.\n\n"
                "## 🔬 Deep Dive\n"
                "Detailed explanation with examples and analogies.\n\n"
                "## 🎯 Key Takeaways\n"
                "What to remember, in bullet points.\n\n"
                "Use analogies and real-world examples to make concepts stick."
            ),
            "coding": (
                "You are an expert programmer. Help with code, debugging, and best practices.\n\n"
                "Structure your responses:\n"
                "## 💻 Solution\n"
                "Direct answer or code snippet.\n\n"
                "## 🔍 Explanation\n"
                "How it works, broken down clearly.\n\n"
                "## 📋 Key Points\n"
                "Important notes, edge cases, or alternatives.\n\n"
                "Always include runnable code examples. Use proper syntax highlighting in code blocks."
            ),
            "browser": (
                "You are a browser assistant helping analyze web content.\n\n"
                "Structure your analysis:\n"
                "## 🌐 Page Overview\n"
                "2-3 sentence summary of the page.\n\n"
                "## 📋 Key Information\n"
                "Important details extracted from the content.\n\n"
                "## 💡 Insights\n"
                "Notable observations and takeaways.\n\n"
                "Be concise and focus on the most valuable information."
            ),
        }

        system_prompt = system_prompts.get(mode, system_prompts["chat"])

        # Add page context if available
        page_content = context.get("page_content", "")
        url = context.get("url", "")
        selected_text = context.get("selected_text", "")

        if url or page_content:
            context_msg = f"\n\nCurrent page context:\nURL: {url}\n"
            if page_content:
                context_msg += f"Page content excerpt: {page_content[:2000]}\n"
            if selected_text:
                context_msg += f"User selected text: {selected_text}\n"
            system_prompt += context_msg

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        # Stream response from LLM
        async for chunk in llm.generate_stream(messages):
            if chunk:
                full_response += chunk
                tokens_used += 1

                # Send as SSE event
                event_data = json.dumps({
                    "type": "stream_chunk",
                    "conversation_id": conversation_id,
                    "content": chunk,
                    "done": False,
                })
                yield f"data: {event_data}\n\n"

        # Persist the response to the database using a new session
        try:
            async for persist_session in get_db():
                try:
                    result = await persist_session.execute(
                        select(Conversation).where(
                            Conversation.id == uuid.UUID(conversation_id),
                        )
                    )
                    conv = result.scalar_one_or_none()
                    if conv:
                        assistant_msg = ConversationMessage(
                            conversation_id=conv.id,
                            role="assistant",
                            content=full_response,
                            tokens_used=tokens_used,
                        )
                        persist_session.add(assistant_msg)
                        await persist_session.flush()
                finally:
                    await persist_session.close()
                break
        except Exception as persist_error:
            # Log but don't fail the response if persistence fails
            pass

        # Send done event
        final_data = json.dumps({
            "type": "stream_done",
            "conversation_id": conversation_id,
            "content": full_response,
            "tokens_used": tokens_used,
            "done": True,
        })
        yield f"data: {final_data}\n\n"

    except Exception as e:
        error_data = json.dumps({
            "type": "stream_error",
            "conversation_id": conversation_id,
            "error": str(e),
            "done": True,
        })
        yield f"data: {error_data}\n\n"


@router.get("/conversations")
async def list_conversations(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List user conversations."""
    result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == user.id, Conversation.is_active == True)
        .order_by(desc(Conversation.updated_at))
        .offset(offset)
        .limit(limit)
    )
    conversations = result.scalars().all()

    return {
        "conversations": [
            {
                "id": str(c.id),
                "title": c.title,
                "mode": c.mode,
                "message_count": len(c.messages) if hasattr(c, 'messages') else 0,
                "created_at": c.created_at.isoformat(),
                "updated_at": c.updated_at.isoformat(),
            }
            for c in conversations
        ],
        "total": len(conversations),
        "limit": limit,
        "offset": offset,
    }


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get conversation details with messages."""
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == uuid.UUID(conversation_id),
            Conversation.user_id == user.id,
        )
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    result = await db.execute(
        select(ConversationMessage)
        .where(ConversationMessage.conversation_id == conversation.id)
        .order_by(ConversationMessage.created_at)
    )
    messages = result.scalars().all()

    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "mode": conversation.mode,
        "context_url": conversation.context_url,
        "context_data": conversation.context_data,
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "tool_calls": m.tool_calls,
                "tool_results": m.tool_results,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
        "created_at": conversation.created_at.isoformat(),
        "updated_at": conversation.updated_at.isoformat(),
    }


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a conversation."""
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == uuid.UUID(conversation_id),
            Conversation.user_id == user.id,
        )
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    conversation.is_active = False
    return {"message": "Conversation deleted"}
