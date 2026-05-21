"""Main FastAPI application for Jarvis AI Research Assistant.

This is the core entry point that configures:
- Database (PostgreSQL + pgvector for vector search)
- WebSocket real-time communication
- AI agent orchestration with LangGraph
- Tool registry for extensible tools
- JWT authentication
- CORS for browser extension support
"""
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, WebSocket, Query
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.config import settings
from app.database import init_db, close_db
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.notes import router as notes_router
from app.api.research import router as research_router
from app.api.tools import router as tools_router
from app.websocket.manager import ws_manager
from app.tools.registry import ToolRegistry


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management.

    - Startup: Initialize database (PostgreSQL + pgvector), tool registry
    - Shutdown: Close database connections
    """
    logger.info(f"Starting {settings.app_name}...")

    # Initialize database (PostgreSQL with pgvector)
    try:
        await init_db()
        logger.info("Database initialized (PostgreSQL + pgvector)")
    except Exception as e:
        logger.warning(f"Database initialization skipped: {e}")

    # Initialize tool registry
    registry = ToolRegistry()
    logger.info(f"Loaded {len(registry.list_tools())} tools")

    yield

    # Cleanup
    await close_db()
    logger.info("Application shutdown complete")


app = FastAPI(
    title=settings.app_name,
    description="AI-powered browser companion for research, learning, and coding",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
# Note: browser extension origins (chrome-extension://<id>) vary per installation,
# so we allow all origins via regex to support any extension ID.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?|chrome-extension://.*|moz-extension://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(notes_router)
app.include_router(research_router)
app.include_router(tools_router)


# Health check endpoint
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": "1.0.0",
        "active_connections": ws_manager.active_connections,
        "active_sessions": ws_manager.active_sessions,
    }


# WebSocket endpoint
@app.websocket("/ws/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    session_id: str,
    token: Optional[str] = Query(None),
):
    """WebSocket endpoint for real-time communication with streaming support.

    In DEV_MODE, authentication is bypassed and a default dev user ID is used.
    """
    user_id = None

    # Use dev user ID when in development mode
    if settings.dev_mode:
        user_id = settings.dev_user_id
    # Authenticate via token if provided (production)
    elif token:
        try:
            from jose import jwt, JWTError
            payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
            user_id = payload.get("sub")
        except JWTError:
            pass

    await ws_manager.handle_websocket(websocket, session_id, user_id)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        workers=1 if settings.debug else settings.workers,
    )
