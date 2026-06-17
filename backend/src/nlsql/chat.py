import uuid
from dataclasses import dataclass, field

from nlsql.sql_agent import AgentResponse, SQLAgent


@dataclass
class Message:
    role: str
    content: str
    sql: str | None = None
    columns: list[str] | None = None
    rows: list[tuple] | None = None
    error: str | None = None


@dataclass
class Session:
    id: str
    messages: list[Message] = field(default_factory=list)
    db_url: str | None = None
    user_id: str | None = None
    name: str = ""

    @property
    def title(self) -> str:
        if self.name:
            return self.name
        for m in self.messages:
            if m.role == "user":
                text = m.content.strip()
                return text[:50] + ("..." if len(text) > 50 else "")
        return "New chat"


class ChatManager:
    def __init__(self):
        self.sessions: dict[str, Session] = {}

    def create_session(
        self, db_url: str | None = None, user_id: str | None = None
    ) -> Session:
        session = Session(id=str(uuid.uuid4()), db_url=db_url, user_id=user_id)
        self.sessions[session.id] = session
        return session

    def get_session(self, session_id: str) -> Session | None:
        return self.sessions.get(session_id)

    def list_sessions(self, user_id: str | None = None) -> list[dict]:
        sessions = self.sessions.values()
        if user_id:
            sessions = [s for s in sessions if s.user_id == user_id]
        result = []
        for s in sorted(sessions, key=lambda x: x.id, reverse=True):
            result.append({
                "id": s.id,
                "name": s.name,
                "title": s.title,
                "message_count": len(s.messages),
            })
        return result

    def rename_session(self, session_id: str, name: str, user_id: str | None = None) -> bool:
        session = self.sessions.get(session_id)
        if not session:
            return False
        if user_id and session.user_id != user_id:
            return False
        session.name = name
        return True

    def delete_session(self, session_id: str, user_id: str | None = None) -> bool:
        session = self.sessions.get(session_id)
        if not session:
            return False
        if user_id and session.user_id != user_id:
            return False
        del self.sessions[session_id]
        return True

    def send_message(
        self,
        session_id: str,
        content: str,
        user_context: dict | None = None,
    ) -> Message:
        session = self.sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")

        user_msg = Message(role="user", content=content)
        session.messages.append(user_msg)

        agent = SQLAgent(db_url=session.db_url, user_context=user_context)
        response: AgentResponse = agent.ask(content)

        assistant_msg = Message(
            role="assistant",
            content=response.answer,
            sql=response.sql,
            columns=response.result.columns if response.result else None,
            rows=response.result.rows if response.result else None,
            error=response.error,
        )
        session.messages.append(assistant_msg)
        return assistant_msg


chat_manager = ChatManager()
