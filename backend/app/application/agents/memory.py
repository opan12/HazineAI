from collections import defaultdict

from backend.app.application.agents.state import AgentState


class AgentMemory:
    """In-memory short-term and long-term memory boundary."""

    def __init__(self) -> None:
        self._short_term: list[AgentState] = []
        self._long_term: dict[str, list[str]] = defaultdict(list)

    def remember(self, state: AgentState) -> None:
        self._short_term.append(state.model_copy(deep=True))
        if state.request.user_id and state.response:
            self._long_term[state.request.user_id].append(state.response)

    def recent(self, limit: int = 10) -> list[AgentState]:
        if limit <= 0:
            return []
        return self._short_term[-limit:]

    def user_history(self, user_id: str, limit: int = 10) -> list[str]:
        if limit <= 0:
            return []
        return self._long_term[user_id][-limit:]
