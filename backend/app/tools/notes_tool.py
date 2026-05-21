"""Notes Tool for saving and retrieving notes."""
from typing import Any, Dict, Optional, List
from datetime import datetime
from app.tools.base import BaseTool, ToolParameter


class NotesTool(BaseTool):
    name: str = "notes"
    description: str = "Save, retrieve, and manage notes"
    parameters = [
        ToolParameter(name="action", type="string", description="Action: 'create', 'get', 'search', 'list'", required=True),
        ToolParameter(name="title", type="string", description="Note title", default=None),
        ToolParameter(name="content", type="string", description="Note content", default=None),
        ToolParameter(name="tags", type="array", description="List of tags", default=None),
        ToolParameter(name="note_id", type="string", description="Note ID for retrieval", default=None),
        ToolParameter(name="query", type="string", description="Search query", default=None),
    ]
    required_params = ["action"]

    # In-memory storage (in production, use database)
    _notes: Dict[str, dict] = {}
    _counter: int = 0

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action", "")

        if action == "create":
            note_id = f"note_{self._counter}"
            self._counter += 1
            note = {
                "id": note_id,
                "title": kwargs.get("title", "Untitled"),
                "content": kwargs.get("content", ""),
                "tags": kwargs.get("tags", []),
                "created_at": datetime.utcnow().isoformat(),
            }
            self._notes[note_id] = note
            return {"note": note, "message": "Note created successfully"}

        elif action == "get":
            note_id = kwargs.get("note_id", "")
            note = self._notes.get(note_id)
            if not note:
                return {"error": "Note not found"}
            return {"note": note}

        elif action == "search":
            query = kwargs.get("query", "").lower()
            results = [
                n for n in self._notes.values()
                if query in n["title"].lower() or query in n["content"].lower()
            ]
            return {"results": results, "total": len(results)}

        elif action == "list":
            return {
                "notes": list(self._notes.values()),
                "total": len(self._notes),
            }

        return {"error": f"Unknown action: {action}"}
