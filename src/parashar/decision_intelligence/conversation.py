"""Sprint 5.6: Context-Aware Grounded Conversational Chart Assistant."""

from __future__ import annotations

import uuid
from typing import Any, Literal

from parashar.astrocore.kundali import Kundali
from parashar.decision_intelligence.decision_evaluator import investigate_question


class ConversationManager:
    """Maintains Kundali-bound conversation turns grounded strictly in computed facts."""

    def __init__(self) -> None:
        self._sessions: dict[str, dict[str, Any]] = {}

    def start_or_get(self, session_id: str | None, kundali_id: str | None = None) -> str:
        if session_id and session_id in self._sessions:
            return session_id
        sid = session_id or f"CHAT-{uuid.uuid4().hex[:8].upper()}"
        self._sessions[sid] = {"kundali_id": kundali_id, "turns": []}
        return sid

    def reply(
        self,
        *,
        session_id: str | None,
        kundali_id: str | None,
        message: str,
        k: Kundali,
        pred: dict[str, Any],
        stability: dict[str, Any],
        yearly_outlook: list[dict[str, Any]],
        ranked_insights: list[dict[str, Any]],
        mode: Literal["simple", "detailed", "scholar"] = "simple",
        lang: Literal["en", "hi"] = "en",
    ) -> dict[str, Any]:
        sid = self.start_or_get(session_id, kundali_id)
        brief = investigate_question(
            question=message,
            k=k,
            pred=pred,
            stability=stability,
            yearly_outlook=yearly_outlook,
            ranked_insights=ranked_insights,
            mode=mode,
            lang=lang,
        )
        turn = {
            "user": message,
            "domain": brief.get("domain"),
            "answer": (
                brief.get("message")
                if brief.get("r03_blocked")
                else brief["summary"].get(lang, brief["summary"]["en"])
            ),
            "evidence_trace": brief.get("evidence_trace", []),
        }
        self._sessions[sid]["turns"].append(turn)
        return {
            "session_id": sid,
            "kundali_id": kundali_id,
            "turn_count": len(self._sessions[sid]["turns"]),
            "reply": turn["answer"],
            "brief": brief,
            "history": self._sessions[sid]["turns"],
        }
