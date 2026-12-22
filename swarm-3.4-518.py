"""Рой агентов на чистом Python: планировщик, параллельные воркеры, проверка."""
from __future__ import annotations
import asyncio
import json
import sys
from dataclasses import dataclass, field

PLANNER_MODEL = "claude-opus-5-5"   # планирует и собирает итог
WORKER_MODEL = "claude-haiku-5-5"   # дешевые исполнители
MAX_WORKERS = 8          # всего подзадач, не больше
MAX_PARALLEL = 4         # одновременно работающих агентов
TOKEN_BUDGET = 200_000   # общий потолок токенов на весь запуск
WORKER_TIMEOUT = 120     # секунд на одного исполнителя


def obj(**props) -> dict:
    """Короткая запись JSON Schema: все поля обязательны, лишние запрещены."""
    return {"type": "object", "properties": props,
            "required": list(props), "additionalProperties": False}


STR = {"type": "string"}
PLAN_SCHEMA = obj(subtasks={"type": "array", "items": obj(id=STR, brief=STR)})
RESULT_SCHEMA = obj(answer=STR, evidence=STR,
                    confidence={"type": "string",
                                "enum": ["low", "medium", "high"]})


VERDICT_SCHEMA = obj(ok={"type": "boolean"}, reason=STR)
REPORT_SCHEMA = obj(report=STR)


@dataclass
class Swarm:
    llm: object                                    # функция вызова модели
    spent: int = 0                                 # израсходовано токенов
    board: dict = field(default_factory=dict)      # общая «доска» результатов

    async def ask(self, model: str, system: str, prompt: str,
                  schema: dict) -> dict:
        if self.spent >= TOKEN_BUDGET:
            raise RuntimeError("бюджет токенов исчерпан")
        data, tokens = await self.llm(model, system, prompt, schema)
        self.spent += tokens
        return data

    async def plan(self, goal: str) -> list[dict]:
        data = await self.ask(
            PLANNER_MODEL,
            "Разбей задачу на независимые подзадачи. Исполнитель не видит ни "
            "исходный запрос, ни соседей, поэтому каждый brief должен быть "
            "самодостаточным: цель, границы и формат ответа. Если задача "
            f"простая, верни одну подзадачу. Не больше {MAX_WORKERS}.",
            goal, PLAN_SCHEMA)
        # Лимит проверяет код, а не только промпт. Номер в id нужен, чтобы
        # одинаковые названия не затирали друг друга на «доске».
        return [{**task, "id": f"{n}. {task['id']}"} for n, task
                in enumerate(data["subtasks"][:MAX_WORKERS], 1)]

    async def work(self, task: dict, gate: asyncio.Semaphore) -> None:
        async with gate:
            try:
                result = await asyncio.wait_for(self.ask(
                    WORKER_MODEL,
                    "Ты исполнитель. Выполни только свою подзадачу. Не "
                    "выдумывай: если данных нет, напиши это и поставь low.",
                    task["brief"], RESULT_SCHEMA), WORKER_TIMEOUT)
                verdict = await self.ask(
                    WORKER_MODEL,
                    "Ты придирчивый проверяющий. Отвечает ли результат на "
                    "задачу и подтвержден ли он? При сомнении ok=false.",
                    json.dumps({"task": task["brief"], "result": result},
                               ensure_ascii=False), VERDICT_SCHEMA)
                self.board[task["id"]] = {**result, **verdict}
            except Exception as error:   # один упавший агент не роняет рой
                self.board[task["id"]] = {
                    "ok": False, "reason": f"{type(error).__name__}: {error}"}

    async def run(self, goal: str) -> str:
        tasks = await self.plan(goal)
        print(f"[ПЛАН] подзадач: {len(tasks)}")
        gate = asyncio.Semaphore(MAX_PARALLEL)
        await asyncio.gather(*(self.work(t, gate) for t in tasks))
        good = {k: v for k, v in self.board.items() if v["ok"]}
        bad = {k: v["reason"] for k, v in self.board.items() if not v["ok"]}
        print(f"[РОЙ] принято: {len(good)}, отклонено: {len(bad)}")
        if not good:
            return f"Ни один результат не прошел проверку: {bad}"
        data = await self.ask(
            PLANNER_MODEL,
            "Собери итоговый отчет только из принятых результатов. Отдельно "
            "перечисли, что осталось непроверенным.",
            json.dumps({"goal": goal, "accepted": good, "rejected": bad},
                       ensure_ascii=False), REPORT_SCHEMA)
        print(f"[СИСТЕМА] израсходовано токенов: {self.spent}")
        return data["report"]


def claude_llm():
    """Настоящий вызов модели через Anthropic SDK."""
    import anthropic
    client = anthropic.AsyncAnthropic(max_retries=4)

    async def call(model, system, prompt, schema):
        response = await client.messages.create(
            model=model,
            max_tokens=16000,
            system=system,
            messages=[{"role": "user", "content": prompt}],
            output_config={"format": {"type": "json_schema",
                                      "schema": schema}},
        )
        if response.stop_reason != "end_turn":
            raise RuntimeError(f"модель остановилась: {response.stop_reason}")
        text = next(b.text for b in response.content if b.type == "text")
        usage = response.usage
        return json.loads(text), usage.input_tokens + usage.output_tokens
    return call


async def fake_llm(model, system, prompt, schema):
    """Заглушка: показывает механику роя без ключа и без расходов."""
    await asyncio.sleep(0.1)
    if schema is PLAN_SCHEMA:
        names = ["LangGraph", "Agent Framework", "CrewAI"]
        return {"subtasks": [{"id": n, "brief": f"Опиши {n}"}
                             for n in names]}, 100
    if schema is RESULT_SCHEMA:
        return {"answer": prompt, "evidence": "заглушка",
                "confidence": "low"}, 100
    if schema is VERDICT_SCHEMA:
        ok = "CrewAI" not in prompt      # один результат «бракуем» нарочно
        return {"ok": ok, "reason": "" if ok else "нет источника"}, 100
    return {"report": "Итоговый отчет (заглушка)."}, 100


if __name__ == "__main__":
    offline = "--offline" in sys.argv
    swarm = Swarm(llm=fake_llm if offline else claude_llm())
    goal = "Сравни три фреймворка для мультиагентных систем."
    print(asyncio.run(swarm.run(goal)))
