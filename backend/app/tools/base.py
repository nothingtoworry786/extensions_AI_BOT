"""Base tool class for the modular tool architecture."""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ToolParameter(BaseModel):
    """Schema for a tool parameter."""
    name: str
    type: str
    description: str
    required: bool = False
    default: Any = None


class BaseTool(ABC):
    """Abstract base class for all tools."""

    name: str = ""
    description: str = ""
    parameters: List[ToolParameter] = []
    required_params: List[str] = []

    def __init__(self):
        if not self.name:
            self.name = self.__class__.__name__.lower().replace("tool", "")

    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with given parameters.
        
        Args:
            **kwargs: Tool-specific parameters
            
        Returns:
            Dict with execution results
        """
        pass

    def validate_params(self, **kwargs) -> None:
        """Validate required parameters are present."""
        for param_name in self.required_params:
            if param_name not in kwargs or kwargs[param_name] is None:
                raise ValueError(f"Required parameter '{param_name}' is missing")

    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for LLM function calling."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    p.name: {
                        "type": p.type,
                        "description": p.description,
                    }
                    for p in self.parameters
                },
                "required": self.required_params,
            },
        }
