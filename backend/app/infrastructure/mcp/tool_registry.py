from __future__ import annotations

from collections.abc import Callable


ToolHandler = Callable[[dict[str, object]], dict[str, object]]


class ControlledToolRegistry:
    """MCP-style allowlist for exposing only approved financial tools."""

    def __init__(self) -> None:
        self._tools: dict[str, tuple[dict[str, object], ToolHandler]] = {}

    def register(
        self,
        definition: dict[str, object],
        handler: ToolHandler,
    ) -> None:
        function = definition.get("function")
        if not isinstance(function, dict) or not isinstance(function.get("name"), str):
            raise ValueError("Geçersiz tool definition.")
        name = function["name"]
        if name in self._tools:
            raise ValueError(f"Tool zaten kayıtlı: {name}")
        self._tools[name] = (definition, handler)

    def definitions(self) -> list[dict[str, object]]:
        return [definition for definition, _ in self._tools.values()]

    def execute(self, name: str, payload: dict[str, object]) -> dict[str, object]:
        if name not in self._tools:
            raise PermissionError(f"Tool allowlist içinde değil: {name}")
        return self._tools[name][1](payload)
