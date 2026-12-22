from dataclasses import dataclass
from typing import Any, Callable, Optional


@dataclass
class StepOutcome:
    success: bool
    result: Any = None
    error: Optional[Exception] = None


class BasicAgentLoop:
    """Голый скелет цикла агента без обработки сбоев.
    Дальше в главе каждая точка этого цикла будет обернута
    отдельным механизмом защиты."""

    def __init__(self, planner: Callable, tools: dict):
        self.planner = planner
        self.tools = tools

    def run(self, task: str, max_steps: int = 10) -> str:
        history = [f"Задача: {task}"]

        for _ in range(max_steps):
            # Точка 1: решение о действии.
            # Здесь в реальной системе стоит проверка политики безопасности
            # (см. главу про защиту экосистемы агентов).
            action_name, action_args = self.planner(history)

            if action_name == "finish":
                return action_args

            tool = self.tools[action_name]

            # Точка 2: вызов инструмента.
            # Здесь начинается зона ответственности таймаутов и ретраев.
            result = tool(**action_args)

            # Точка 3: интерпретация результата и переход к следующему шагу.
            # Здесь начинается зона ответственности отката состояния,
            # если результат оказался неприемлемым для продолжения плана.
            history.append(f"Наблюдение: {result}")

        return "Лимит шагов исчерпан"
