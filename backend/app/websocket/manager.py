"""WebSocket Manager for real-time communication with clients."""
from typing import Any, Dict, List, Optional, Set
import json
import asyncio
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime
import uuid


class WebSocketManager:
    """Manages WebSocket connections and message broadcasting."""

    def __init__(self):
        # Map of session_id -> set of WebSocket connections
        self._connections: Dict[str, Set[WebSocket]] = {}
        # Map of user_id -> set of session_ids
        self._user_sessions: Dict[str, Set[str]] = {}

    async def connect(self, websocket: WebSocket, session_id: str, user_id: Optional[str] = None):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        
        if session_id not in self._connections:
            self._connections[session_id] = set()
        self._connections[session_id].add(websocket)

        if user_id:
            if user_id not in self._user_sessions:
                self._user_sessions[user_id] = set()
            self._user_sessions[user_id].add(session_id)

        # Send connection confirmation
        await self.send_message(websocket, {
            "type": "connection_established",
            "session_id": session_id,
            "timestamp": datetime.utcnow().isoformat(),
        })

    async def disconnect(self, websocket: WebSocket, session_id: str, user_id: Optional[str] = None):
        """Remove a WebSocket connection."""
        if session_id in self._connections:
            self._connections[session_id].discard(websocket)
            if not self._connections[session_id]:
                del self._connections[session_id]

        if user_id and user_id in self._user_sessions:
            self._user_sessions[user_id].discard(session_id)
            if not self._user_sessions[user_id]:
                del self._user_sessions[user_id]

    async def send_message(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send a JSON message to a single WebSocket."""
        try:
            await websocket.send_json(message)
        except Exception:
            pass

    async def broadcast_to_session(self, session_id: str, message: Dict[str, Any]):
        """Broadcast a message to all connections in a session."""
        if session_id not in self._connections:
            return

        disconnected = set()
        for websocket in self._connections[session_id]:
            try:
                await websocket.send_json(message)
            except Exception:
                disconnected.add(websocket)

        # Cleanup disconnected clients
        for ws in disconnected:
            self._connections[session_id].discard(ws)

    async def broadcast_to_user(self, user_id: str, message: Dict[str, Any]):
        """Broadcast a message to all sessions of a user."""
        if user_id not in self._user_sessions:
            return

        for session_id in self._user_sessions[user_id]:
            await self.broadcast_to_session(session_id, message)

    async def send_streaming_chunk(
        self,
        websocket: WebSocket,
        chunk: str,
        conversation_id: str,
        done: bool = False,
    ):
        """Send a streaming response chunk."""
        await self.send_message(websocket, {
            "type": "stream_chunk",
            "conversation_id": conversation_id,
            "content": chunk,
            "done": done,
            "timestamp": datetime.utcnow().isoformat(),
        })

    async def send_agent_event(
        self,
        session_id: str,
        event_type: str,
        data: Dict[str, Any],
    ):
        """Send an agent-related event (e.g., tool execution status)."""
        await self.broadcast_to_session(session_id, {
            "type": "agent_event",
            "event_type": event_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat(),
        })

    async def handle_websocket(self, websocket: WebSocket, session_id: str, user_id: Optional[str] = None):
        """Handle a WebSocket connection lifecycle."""
        await self.connect(websocket, session_id, user_id)
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                await self._handle_message(websocket, message, session_id)
        except WebSocketDisconnect:
            await self.disconnect(websocket, session_id, user_id)
        except Exception as e:
            await self.disconnect(websocket, session_id, user_id)

    async def _handle_message(self, websocket: WebSocket, message: Dict[str, Any], session_id: str):
        """Handle incoming WebSocket messages."""
        msg_type = message.get("type", "")

        if msg_type == "ping":
            await self.send_message(websocket, {
                "type": "pong",
                "timestamp": datetime.utcnow().isoformat(),
            })

        elif msg_type == "typing":
            await self.broadcast_to_session(session_id, {
                "type": "typing_indicator",
                "is_typing": message.get("is_typing", False),
            })

        elif msg_type == "page_update":
            await self.broadcast_to_session(session_id, {
                "type": "page_context_updated",
                "url": message.get("url"),
                "title": message.get("title"),
            })

    @property
    def active_connections(self) -> int:
        """Get total number of active connections."""
        total = 0
        for connections in self._connections.values():
            total += len(connections)
        return total

    @property
    def active_sessions(self) -> int:
        """Get number of active sessions."""
        return len(self._connections)


# Global WebSocket manager instance
ws_manager = WebSocketManager()
