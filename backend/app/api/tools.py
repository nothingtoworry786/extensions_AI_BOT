"""Tools API routes for managing and executing tools."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Any, Dict

from app.api.auth import get_current_user
from app.models.user import User
from app.tools.registry import ToolRegistry

router = APIRouter(prefix="/api/tools", tags=["Tools"])


class ToolExecuteRequest(BaseModel):
    tool_name: str
    params: Dict[str, Any] = {}


@router.get("")
async def list_tools(user: User = Depends(get_current_user)):
    """List all available tools."""
    registry = ToolRegistry()
    tools = registry.list_tools()
    return {
        "tools": [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "required_params": tool.required_params,
            }
            for tool in tools
        ],
        "total": len(tools),
    }


@router.post("/execute")
async def execute_tool(
    request: ToolExecuteRequest,
    user: User = Depends(get_current_user),
):
    """Execute a specific tool."""
    registry = ToolRegistry()
    try:
        result = await registry.execute(request.tool_name, **request.params)
        return {"tool": request.tool_name, "result": result}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tool execution failed: {str(e)}")
