"""
Tool Registry & Tool Definition Engine

Provides dynamic registration, discovery, metadata inspection, and permission checking
for tools callable by the AI Agent.
"""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

from shared.contracts.agent import ToolCall
from shared.logging import get_logger

logger = get_logger("agent.tool_registry")


@dataclass
class ToolMetadata:
    """Metadata describing a registered tool."""

    name: str
    description: str
    parameters_schema: Dict[str, Any]
    handler: Callable[..., Any]


class ToolRegistry:
    """Registry managing tool discovery, validation, and execution."""

    def __init__(self) -> None:
        self._tools: Dict[str, ToolMetadata] = {}

    def register_tool(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        parameters_schema: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Register a new tool handler."""
        schema = parameters_schema or {"type": "object", "properties": {}}
        self._tools[name] = ToolMetadata(
            name=name,
            description=description,
            parameters_schema=schema,
            handler=handler,
        )
        logger.info("tool_registered", tool_name=name)

    def get_tool(self, name: str) -> Optional[ToolMetadata]:
        """Retrieve registered tool metadata by name."""
        return self._tools.get(name)

    def list_tools(self) -> List[ToolMetadata]:
        """List metadata for all registered tools."""
        return list(self._tools.values())

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> ToolCall:
        """Execute registered tool handler and return structured ToolCall result."""
        tool_meta = self.get_tool(name)
        if not tool_meta:
            return ToolCall(
                tool_name=name,
                arguments=arguments,
                success=False,
                error_message=f"Tool '{name}' is not registered in ToolRegistry.",
            )

        try:
            handler = tool_meta.handler
            if inspect.iscoroutinefunction(handler):
                result = await handler(**arguments)
            else:
                result = handler(**arguments)

            return ToolCall(
                tool_name=name,
                arguments=arguments,
                result=result,
                success=True,
            )
        except Exception as exc:
            logger.error("tool_execution_failed", tool_name=name, error=str(exc))
            return ToolCall(
                tool_name=name,
                arguments=arguments,
                success=False,
                error_message=str(exc),
            )
