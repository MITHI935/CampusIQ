import time
from typing import Dict, Any

class SessionContextManager:
    def __init__(self, session_ttl_seconds: int = 3600):
        # session_id -> context dict
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self.session_ttl_seconds = session_ttl_seconds

    def get_context(self, session_id: str) -> Dict[str, Any]:
        self._cleanup_expired()
        if session_id not in self._sessions:
            self._sessions[session_id] = {
                "last_course": None,
                "last_intent": None,
                "history": [],
                "preferred_language": "en",
                "last_active": time.time()
            }
        self._sessions[session_id]["last_active"] = time.time()
        return self._sessions[session_id]

    def update_context(self, session_id: str, course: str = None, intent: str = None, language: str = None):
        ctx = self.get_context(session_id)
        if course:
            ctx["last_course"] = course
        if intent:
            ctx["last_intent"] = intent
        if language:
            ctx["preferred_language"] = language
        ctx["last_active"] = time.time()

    def add_message(self, session_id: str, sender: str, message: str, meta: dict = None):
        ctx = self.get_context(session_id)
        ctx["history"].append({
            "sender": sender,
            "message": message,
            "meta": meta or {},
            "timestamp": time.time()
        })
        ctx["last_active"] = time.time()

    def clear_context(self, session_id: str):
        if session_id in self._sessions:
            del self._sessions[session_id]

    def _cleanup_expired(self):
        now = time.time()
        expired = [sid for sid, data in self._sessions.items() if now - data.get("last_active", 0) > self.session_ttl_seconds]
        for sid in expired:
            del self._sessions[sid]

# Global session context manager instance
context_manager = SessionContextManager()
