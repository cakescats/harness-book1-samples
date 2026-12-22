"""Evaluator-Optimizer на LangGraph: два узла графа вместо ручного цикла.

Тот же паттерн, что и в offline-версии на чистом Python: узел "оценка"
здесь — детерминированная проверка тестами, а вместо ручного while-цикла
маршрутизацию делает сам граф.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
from typing import TypedDict

from langgraph.graph import StateGraph, END

MAX_ITERATIONS = 3

UNIT_TESTS = """
import unittest
from solution import is_palindrome

class TestPalindrome(unittest.TestCase):
    def test_punctuation(self):
        self.assertTrue(is_palindrome("Madam, I'm Adam."))
    def test_negative(self):
        self.assertFalse(is_palindrome("hello world"))

if __name__ == "__main__":
    unittest.main()
"""


class State(TypedDict):
    task: str
    code: str
    feedback: str
    iteration: int
    status: str # "revise" | "success" | "exhausted"


def call_llm(system: str, user: str) -> str:
    """Оффлайн-заглушка. С ANTHROPIC_API_KEY в окружении замените на
    настоящий client.messages.create(...) — сигнатура функции не меняется."""
    if "Замечания" not in user:
        return "def is_palindrome(text):\n    return text.lower() == text.lower()[::-1]"
    return (
        "import re\n\n"
        "def is_palindrome(text):\n"
        "    cleaned = re.sub(r'[^a-zA-Z0-9]', '', text).lower()\n"
        "    return cleaned == cleaned[::-1]"
    )


def generate(state: State) -> State:
    prompt = f"Задача: {state['task']}"
    if state.get("feedback"):
        prompt += f"\nЗамечания оценщика: {state['feedback']}"
    code = call_llm("Ты — GENERATOR.", prompt)
    print(f"[Генератор, итерация {state['iteration'] + 1}]\n{code}\n")
    return {**state, "code": code, "iteration": state["iteration"] + 1}


def evaluate(state: State) -> State:
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, "solution.py"), "w").write(state["code"])
        open(os.path.join(tmp, "test_solution.py"), "w").write(UNIT_TESTS)
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "test_solution"],
            cwd=tmp, capture_output=True, text=True, timeout=10,
        )

    if result.returncode == 0:
        print("[Оценщик] тесты прошли — PASS")
        return {**state, "status": "success"}

    if state["iteration"] >= MAX_ITERATIONS:
        print("[Оценщик] лимит итераций исчерпан")
        return {**state, "status": "exhausted"}

    print(f"[Оценщик] тесты не прошли:\n{result.stderr.strip()[-200:]}")
    return {**state, "status": "revise", "feedback": result.stderr.strip()}


def route(state: State) -> str:
    return "generate" if state["status"] == "revise" else END


graph = StateGraph(State)
graph.add_node("generate", generate)
graph.add_node("evaluate", evaluate)
graph.set_entry_point("generate")
graph.add_edge("generate", "evaluate")
graph.add_conditional_edges("evaluate", route, {"generate": "generate", END: END})

app = graph.compile()


if __name__ == "__main__":
    final = app.invoke({
        "task": "Функция is_palindrome(text) -> bool, игнорирующая регистр, пробелы и пунктуацию.",
        "code": "", "feedback": "", "iteration": 0, "status": "",
    })
    print("\n=== Итог ===")
    print(json.dumps({"status": final["status"], "iterations": final["iteration"]}, ensure_ascii=False))
