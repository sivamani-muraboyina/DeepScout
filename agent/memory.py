from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Message:
    role: str  # "user" or "assistant"
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%H:%M"))


@dataclass
class ResearchSession:
    topic: str
    messages: list[Message] = field(default_factory=list)
    sources_used: list[dict] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))

    def add_message(self, role: str, content: str):
        self.messages.append(Message(role=role, content=content))

    def get_context_string(self, last_n: int = 4) -> str:
        """Return last N messages as a formatted string for LLM context."""
        recent = self.messages[-last_n:] if len(self.messages) > last_n else self.messages
        lines = []
        for m in recent:
            prefix = "User" if m.role == "user" else "Assistant"
            lines.append(f"{prefix}: {m.content[:300]}")
        return "\n".join(lines)

    def add_sources(self, sources: list[dict]):
        existing_urls = {s.get("url") for s in self.sources_used}
        for s in sources:
            if s.get("url") not in existing_urls:
                self.sources_used.append(s)
                existing_urls.add(s.get("url"))


class MemoryManager:
    """Manages the active research session in Streamlit session state."""

    @staticmethod
    def get_session(st_session) -> Optional[ResearchSession]:
        return st_session.get("research_session", None)

    @staticmethod
    def create_session(st_session, topic: str) -> ResearchSession:
        session = ResearchSession(topic=topic)
        st_session["research_session"] = session
        return session

    @staticmethod
    def clear_session(st_session):
        if "research_session" in st_session:
            del st_session["research_session"]

    @staticmethod
    def has_active_session(st_session) -> bool:
        return "research_session" in st_session and st_session["research_session"] is not None
