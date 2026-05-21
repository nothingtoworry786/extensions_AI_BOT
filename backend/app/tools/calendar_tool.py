"""Calendar Tool for scheduling and calendar management."""
from typing import Any, Dict, Optional, List
from datetime import datetime, timedelta
from app.tools.base import BaseTool, ToolParameter


class CalendarTool(BaseTool):
    name: str = "calendar"
    description: str = "Manage calendar events, schedules, and reminders"
    parameters = [
        ToolParameter(name="action", type="string", description="Action: 'list', 'create', 'find_slot', 'remind'", required=True),
        ToolParameter(name="date", type="string", description="Date (YYYY-MM-DD)", default=None),
        ToolParameter(name="title", type="string", description="Event title", default=None),
        ToolParameter(name="duration_minutes", type="integer", description="Event duration in minutes", default=60),
        ToolParameter(name="description", type="string", description="Event description", default=None),
    ]
    required_params = ["action"]

    # In-memory storage (in production, use a calendar API or database)
    _events: List[Dict[str, Any]] = []

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action", "")

        if action == "list":
            date_str = kwargs.get("date")
            if date_str:
                try:
                    target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                    events = [
                        e for e in self._events
                        if datetime.fromisoformat(e["start"]).date() == target_date
                    ]
                except ValueError:
                    return {"error": "Invalid date format. Use YYYY-MM-DD"}
            else:
                events = self._events[-20:]  # Last 20 events

            return {
                "events": [
                    {
                        "title": e["title"],
                        "start": e["start"],
                        "end": e["end"],
                        "description": e.get("description", ""),
                    }
                    for e in events
                ],
                "total": len(events),
                "date": date_str or "all",
            }

        elif action == "create":
            title = kwargs.get("title", "Untitled Event")
            date_str = kwargs.get("date", datetime.now().strftime("%Y-%m-%d"))
            duration = int(kwargs.get("duration_minutes", 60))
            description = kwargs.get("description", "")

            try:
                start_time = datetime.strptime(f"{date_str} 09:00", "%Y-%m-%d %H:%M")
            except ValueError:
                return {"error": "Invalid date format. Use YYYY-MM-DD"}

            event = {
                "id": f"event_{len(self._events)}",
                "title": title,
                "start": start_time.isoformat(),
                "end": (start_time + timedelta(minutes=duration)).isoformat(),
                "description": description,
                "created_at": datetime.utcnow().isoformat(),
            }
            self._events.append(event)

            return {
                "event": event,
                "message": f"Event '{title}' created on {date_str}",
            }

        elif action == "find_slot":
            date_str = kwargs.get("date", datetime.now().strftime("%Y-%m-%d"))
            duration = int(kwargs.get("duration_minutes", 60))

            try:
                target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                return {"error": "Invalid date format. Use YYYY-MM-DD"}

            # Find available slots (simple heuristic)
            day_events = [
                e for e in self._events
                if datetime.fromisoformat(e["start"]).date() == target_date
            ]

            # Suggest slots from 9 AM to 5 PM
            available_slots = []
            current_slot = datetime.combine(target_date, datetime.min.time().replace(hour=9))

            while current_slot.hour < 17:
                slot_end = current_slot + timedelta(minutes=duration)
                is_free = True

                for event in day_events:
                    event_start = datetime.fromisoformat(event["start"])
                    event_end = datetime.fromisoformat(event["end"])
                    if current_slot < event_end and slot_end > event_start:
                        is_free = False
                        current_slot = event_end
                        break

                if is_free:
                    available_slots.append({
                        "start": current_slot.isoformat(),
                        "end": slot_end.isoformat(),
                        "duration_minutes": duration,
                    })
                    current_slot = slot_end
                else:
                    continue

            return {
                "date": date_str,
                "available_slots": available_slots[:5],
                "total_slots": len(available_slots),
            }

        elif action == "remind":
            return {
                "message": "Reminder system active",
                "note": "Calendar reminders require notification service integration",
                "active_reminders": len([e for e in self._events 
                    if datetime.fromisoformat(e["start"]) > datetime.utcnow()]),
            }

        return {"error": f"Unknown action: {action}"}
