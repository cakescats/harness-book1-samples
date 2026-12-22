"""Simple multi-agent coordinator with a supervisor and two specialist agents."""

from __future__ import annotations

import json
import os
import re
import urllib.request

SUPERVISOR_PROMPT = """Вы супервайзер. Доступны специалисты:
- RESEARCHER: ищет факты.
- WRITER: пишет итоговый текст по фактам.

Команды:
CALL: RESEARCHER("запрос")
CALL: WRITER("факты и задача")
FINAL_RESPONSE: итог
"""

WRITER_PROMPT = """Вы агент-писатель. Пишите коротко, без выдуманных фактов, только на основе переданных данных."""


def search_web(query: str) -> str:
    return (
        f"Результаты поиска по запросу '{query}': агентные IDE развиваются "
        "в сторону планирования, исполнения, проверки и работы с браузером, "
        "терминалом и файлами."
    )


def call_llm(
    messages: list[dict[str, str]],
    api_key: str | None = None,
    model: str = "gpt-6.1-terra",
) -> str:
    if not api_key:
        joined = "\n".join(m["content"] for m in messages)
        if messages[0]["content"] == WRITER_PROMPT:
            return "Отчет: " + joined.split("RESEARCHER: ", 1)[-1]
        if "Результат работы RESEARCHER" in joined and "Результат работы WRITER" not in joined:
            return 'CALL: WRITER("Сделай краткий отчет по найденным фактам.")'
        if "Результат работы WRITER" in joined:
            return "FINAL_RESPONSE: " + joined.split("Результат работы WRITER: ", 1)[1]
        return 'CALL: RESEARCHER("agentic IDE planning execution verification")'

    payload = {"model": model, "messages": messages}
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"].strip()


def extract_call(response: str, role: str) -> str | None:
    pattern = rf'CALL:\s*{role}\("(.+?)"\)'
    match = re.search(pattern, response, re.DOTALL)
    return match.group(1).strip() if match else None


class MultiAgentCoordinator:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key

    def run_workflow(self, user_query: str, max_turns: int = 6) -> str:
        supervisor_messages = [
            {"role": "system", "content": SUPERVISOR_PROMPT},
            {"role": "user", "content": user_query},
        ]

        for _ in range(max_turns):
            response = call_llm(supervisor_messages, api_key=self.api_key)
            print(f"[Супервайзер] {response}")
            supervisor_messages.append({"role": "assistant", "content": response})

            if "FINAL_RESPONSE:" in response:
                return response.split("FINAL_RESPONSE:", 1)[1].strip()

            researcher_query = extract_call(response, "RESEARCHER")
            if researcher_query:
                result = search_web(researcher_query)
                supervisor_messages.append(
                    {"role": "user", "content": f"Результат работы RESEARCHER: {result}"}
                )
                continue

            writer_input = extract_call(response, "WRITER")
            if writer_input:
                writer_messages = [
                    {"role": "system", "content": WRITER_PROMPT},
                    {"role": "user", "content": writer_input + "\n" + "\n".join(
                        m["content"] for m in supervisor_messages
                        if m["content"].startswith("Результат работы RESEARCHER"))},
                ]
                writer_result = call_llm(writer_messages, api_key=self.api_key)
                supervisor_messages.append(
                    {"role": "user", "content": f"Результат работы WRITER: {writer_result}"}
                )
                continue

            return f"Нераспознанная команда супервайзера: {response}"

        return "Лимит шагов многоагентного сценария исчерпан."


if __name__ == "__main__":
    coordinator = MultiAgentCoordinator(api_key=os.getenv("OPENAI_API_KEY"))
    print(coordinator.run_workflow("Подготовь краткий отчет об agentic IDE."))
