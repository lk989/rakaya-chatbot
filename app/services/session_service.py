import uuid


class SessionService:
    def __init__(self):
        self._sessions: dict[str, dict] = {}

    def create_session(self, database: str | None = None) -> str:
        session_id = uuid.uuid4().hex[:12]
        self._sessions[session_id] = {
            "messages": [],
            "database": database,
        }
        return session_id

    def get_session(self, session_id: str) -> dict | None:
        return self._sessions.get(session_id)

    def add_message(self, session_id: str, role: str, content: str):
        self._sessions[session_id]["messages"].append(
            {"role": role, "content": content}
        )

    def get_messages(self, session_id: str) -> list[dict]:
        session = self._sessions.get(session_id)
        if not session:
            return []
        return session["messages"]

    def list_sessions(self) -> list[dict]:
        return [
            {"session_id": sid, "database": s["database"], "message_count": len(s["messages"])}
            for sid, s in self._sessions.items()
        ]
