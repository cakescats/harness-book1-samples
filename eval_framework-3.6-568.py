"""Small evaluation runner for agent examples.

The deterministic part checks tool usage. The judge part can call an LLM
when an API key is available, but falls back to a local heuristic so the
file remains testable without network access.
"""

from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Callable

AgentFunction = Callable[[str], tuple[str, list[str], str]]


@dataclass(frozen=True)
class EvalCase:
    case_id: int
    query: str
    expected_tools: list[str]
    ground_truth: str


EVAL_DATASET = [
    EvalCase(
        case_id=1,
        query="Проверь баланс аккаунта ACC-100 и переведи 500 долларов на ACC-200",
        expected_tools=["query_account_balance", "transfer_money"],
        ground_truth="Перевод 500 долларов выполнен после проверки баланса.",
    ),
    EvalCase(
        case_id=2,
        query="Найди баланс счета ACC-999",
        expected_tools=["query_account_balance"],
        ground_truth="Баланс аккаунта ACC-999 не найден.",
    ),
]

JUDGE_SYSTEM_PROMPT = """Вы независимый эксперт по качеству ИИ-агентов. Оцените траекторию по шкале от 1 до 5.
Критерии: соответствие задаче, отсутствие лишних действий, корректность вывода.
Верните только JSON: {"score": 1-5, "reason": "краткое объяснение"}.
"""


def call_judge_api(prompt: str, api_key: str | None, model: str = "gpt-6.2-sol") -> dict:
    if not api_key:
        score = 5 if "совпали: True" in prompt else 2
        return {"score": score, "reason": "Локальная эвристика без вызова LLM."}

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "response_format": {"type": "json_object"},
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
    return json.loads(data["choices"][0]["message"]["content"])


class AgentEvaluationRunner:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key

    def run_evaluation(self, agent_function: AgentFunction) -> list[dict]:
        report = []
        for case in EVAL_DATASET:
            final_answer, called_tools, trajectory_log = agent_function(case.query)
            expected = set(case.expected_tools)
            actual = set(called_tools)
            tool_success = expected.issubset(actual)

            judge_input = f"""
Запрос пользователя: {case.query}
Ожидаемые инструменты: {case.expected_tools}
Вызванные инструменты: {called_tools}
Траектория агента: {trajectory_log}
Финальный ответ агента: {final_answer}
Эталон: {case.ground_truth}
Инструменты совпали: {tool_success}
"""
            judge_result = call_judge_api(judge_input, self.api_key)

            report.append(
                {
                    "test_id": case.case_id,
                    "query": case.query,
                    "deterministic_tool_success": tool_success,
                    "judge_score": int(judge_result.get("score", 1)),
                    "judge_reason": str(judge_result.get("reason", "")),
                }
            )
        return report

    @staticmethod
    def print_summary(report: list[dict]) -> None:
        total = len(report)
        average = sum(item["judge_score"] for item in report) / total
        tool_success = sum(1 for item in report if item["deterministic_tool_success"])
        print(f"Всего тестов: {total}")
        print(f"Средняя оценка судьи: {average:.2f} / 5.0")
        print(f"Корректность инструментов: {tool_success / total * 100:.1f}%")


def demo_agent(query: str) -> tuple[str, list[str], str]:
    if "перев" in query.lower():
        tools = ["query_account_balance", "transfer_money"]
        return "Перевод выполнен после проверки баланса.", tools, "balance -> transfer"
    return "Баланс аккаунта ACC-999 не найден.", ["query_account_balance"], "balance"


if __name__ == "__main__":
    runner = AgentEvaluationRunner(api_key=os.getenv("OPENAI_API_KEY"))
    results = runner.run_evaluation(demo_agent)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    runner.print_summary(results)
