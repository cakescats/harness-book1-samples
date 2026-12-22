"""Minimal Human-in-the-Loop agent example.

The script runs without external dependencies. If OPENAI_API_KEY is set, it
can call an OpenAI-compatible Chat Completions endpoint. Without a key it
uses a small deterministic mock so the example stays executable in a book
repo.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable

Tool = Callable[..., str]


def query_account_balance(account_id: str) -> str:
    return f"Баланс аккаунта {account_id}: 4500 долларов."


def transfer_money(from_account: str, to_account: str, amount: float) -> str:
    return (
        f"Перевод выполнен: {amount} долларов с аккаунта "
        f"{from_account} на аккаунт {to_account}."
    )


TOOLS: dict[str, Tool] = {
    "query_account_balance": query_account_balance,
    "transfer_money": transfer_money,
}

CRITICAL_TOOLS = {"transfer_money"}

SYSTEM_PROMPT = """Вы банковский ассистент. Доступные инструменты:
- query_account_balance({"account_id": "ACC-100"})
- transfer_money({"from_account": "ACC-100", "to_account": "ACC-200", "amount": 500})

Если нужен инструмент, ответьте строго в формате:
Thought: короткое объяснение
Action: tool_name({"json": "arguments"})

Когда задача решена, ответьте:
Final Answer: итог для пользователя
"""


@dataclass
class ToolCall:
    name: str
    arguments: dict[str, Any]


def call_llm(
    messages: list[dict[str, str]],
    api_key: str | None = None,
    model: str = "gpt-6.1-terra",
) -> str:
    if not api_key:
        last_user = messages[-1]["content"].lower()
        if "observation:" in last_user:
            return "Final Answer: операция обработана с учетом результата инструмента."
        if "перев" in last_user:
            return (
                'Thought: нужен перевод, это критическое действие.\n'
                'Action: transfer_money({"from_account": "ACC-100", '
                '"to_account": "ACC-200", "amount": 500})'
            )
        return (
            'Thought: нужно проверить баланс.\n'
            'Action: query_account_balance({"account_id": "ACC-100"})'
        )

    payload = {
        "model": model,
        "messages": messages,
    }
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


def parse_action(text: str) -> ToolCall | None:
    match = re.search(r"Action:\s*(\w+)\((\{.*\})\)", text, re.DOTALL)
    if not match:
        return None
    name = match.group(1)
    raw_args = match.group(2)
    try:
        args = json.loads(raw_args)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Не удалось разобрать JSON-аргументы: {raw_args}") from exc
    if not isinstance(args, dict):
        raise ValueError("Аргументы инструмента должны быть JSON-объектом.")
    return ToolCall(name=name, arguments=args)


def ask_human(call: ToolCall) -> tuple[bool, dict[str, Any] | None, str | None]:
    print("\n[HITL] Агент просит выполнить критическое действие.")
    print(f"Инструмент: {call.name}")
    print(f"Аргументы: {json.dumps(call.arguments, ensure_ascii=False)}")
    choice = input("Y - одобрить, N - отклонить, E - изменить аргументы: ").strip().upper()
    if choice == "Y":
        return True, call.arguments, None
    if choice == "N":
        reason = input("Причина отклонения: ").strip() or "без пояснения"
        return False, None, reason
    if choice == "E":
        edited = input("Новые аргументы JSON: ").strip()
        return True, json.loads(edited), None
    return False, None, "некорректный выбор оператора"


def run_hitl_agent(user_query: str, api_key: str | None = None, max_steps: int = 5) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query},
    ]

    for step in range(1, max_steps + 1):
        response = call_llm(messages, api_key=api_key)
        print(f"\n--- Шаг {step} ---")
        print(response)
        messages.append({"role": "assistant", "content": response})

        if "Final Answer:" in response:
            return response.split("Final Answer:", 1)[1].strip()

        tool_call = parse_action(response)
        if not tool_call:
            return "Агент не вернул действие и не завершил задачу."

        if tool_call.name not in TOOLS:
            observation = f"Ошибка: инструмент {tool_call.name} не зарегистрирован."
        elif tool_call.name in CRITICAL_TOOLS:
            approved, edited_args, reason = ask_human(tool_call)
            if approved and edited_args is not None:
                observation = TOOLS[tool_call.name](**edited_args)
            else:
                observation = f"Действие заблокировано человеком. Причина: {reason}"
        else:
            observation = TOOLS[tool_call.name](**tool_call.arguments)

        print(f"Observation: {observation}")
        messages.append({"role": "user", "content": f"Observation: {observation}"})

    return "Лимит шагов исчерпан."


if __name__ == "__main__":
    key = os.getenv("OPENAI_API_KEY")
    result = run_hitl_agent("Проверь ACC-100 и переведи 500 долларов на ACC-200", key)
    print(f"\nИтог: {result}")
