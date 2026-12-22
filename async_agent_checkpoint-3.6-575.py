"""Checkpointing example for a Human-in-the-Loop agent flow."""

from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class AgentState:
    session_id: str
    status: str
    messages: list[dict[str, str]]
    pending_action: dict[str, Any] | None = None


# Храним не объект, а его JSON-снимок — так же, как это делала бы
# строка в PostgreSQL или значение в Redis. Если класть сам объект,
# он остается живым между шагами и «восстановление» ничего не делает.
CHECKPOINT_DB: dict[str, str] = {}


class StatefulAgentOrchestrator:
    def __init__(self) -> None:
        self.storage = CHECKPOINT_DB

    def _save(self, state: AgentState) -> None:
        self.storage[state.session_id] = json.dumps(asdict(state), ensure_ascii=False)

    def create_session(self, user_query: str) -> str:
        session_id = str(uuid.uuid4())
        state = AgentState(
            session_id=session_id,
            status="RUNNING",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Вы финансовый агент. Для переводов создавайте "
                        "pending_action и ждите решения человека."
                    ),
                },
                {"role": "user", "content": user_query},
            ],
        )
        self._save(state)
        return session_id

    def run_step(self, session_id: str) -> AgentState:
        state = self._get_state(session_id)
        if state.status != "RUNNING":
            return state

        last_message = state.messages[-1]["content"].lower()

        if last_message.startswith("observation:"):
            state.messages.append(
                {
                    "role": "assistant",
                    "content": "Задача завершена с учетом решения человека.",
                }
            )
            state.status = "COMPLETED"
            self._save(state)
            return state

        if "перев" in last_message and state.pending_action is None:
            state.pending_action = {
                "name": "transfer_money",
                "arguments": {
                    "from_account": "ACC-100",
                    "to_account": "ACC-200",
                    "amount": 500,
                },
            }
            state.status = "SUSPENDED"
            self._save(state)
            return state

        state.messages.append(
            {
                "role": "assistant",
                "content": "Задача завершена. Критических действий не требуется.",
            }
        )
        state.status = "COMPLETED"
        self._save(state)
        return state

    def handle_human_decision(
        self,
        session_id: str,
        approved: bool,
        feedback: str | None = None,
    ) -> AgentState:
        state = self._get_state(session_id)
        if state.status != "SUSPENDED" or state.pending_action is None:
            raise RuntimeError("Сессия не ожидает решения человека.")

        action = state.pending_action
        if approved:
            args = action["arguments"]
            observation = (
                f"Перевод {args['amount']} долларов с {args['from_account']} "
                f"на {args['to_account']} выполнен."
            )
        else:
            observation = f"Действие отклонено оператором. Причина: {feedback or 'не указана'}"

        state.messages.append({"role": "user", "content": f"Observation: {observation}"})
        state.pending_action = None
        state.status = "RUNNING"
        self._save(state)
        return self.run_step(session_id)

    def _get_state(self, session_id: str) -> AgentState:
        try:
            return AgentState(**json.loads(self.storage[session_id]))
        except KeyError as exc:
            raise KeyError(f"Сессия {session_id} не найдена.") from exc


if __name__ == "__main__":
    orchestrator = StatefulAgentOrchestrator()
    sid = orchestrator.create_session("Переведи 500 долларов с ACC-100 на ACC-200")
    print(orchestrator.run_step(sid).status)
    print("снимок в базе:", CHECKPOINT_DB[sid][:90], "...")

    # Решение человека обрабатывает другой оркестратор — как другой процесс
    print(StatefulAgentOrchestrator().handle_human_decision(sid, approved=True).status)
