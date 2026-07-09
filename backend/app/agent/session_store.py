from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SessionContext:
    current_interaction_id: int | None = None
    selected_hcp_id: int | None = None
    messages: list[object] = field(default_factory=list)


_sessions: dict[str, SessionContext] = {}


def get_session(session_id: str) -> SessionContext:
    if session_id not in _sessions:
        _sessions[session_id] = SessionContext()
    return _sessions[session_id]
