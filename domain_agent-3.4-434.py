from dataclasses import dataclass


@dataclass
class Agent:
    name: str
    role: str                     # роль, а не разовая задача
    domain: str                   # доменная привязка
    tools: dict                   # инструменты, доступные агенту
    authoritative_sources: list   # утвержденные источники данных
    memory: "AgentMemory"         # память о прошлых задачах

    def __post_init__(self):
        # принцип 4: контролируемый доступ – не больше пяти инструментов на роль
        if len(self.tools) > 5:
            raise ValueError(
                f"У агента '{self.name}' {len(self.tools)} инструментов. "
                "Рассмотрите разделение роли между несколькими агентами."
            )

    def act(self, llm, task: str) -> str:
        context = self.memory.recall(task)
        draft = llm.complete(f"Ты {self.role} ({self.domain}). Задача: {task}\nКонтекст: {context}")
        return self.reflect(llm, task, draft)

    def reflect(self, llm, task: str, draft: str) -> str:
        # принцип 5: рефлексивный цикл поверх обычного ReAct-шага
        past_examples = self.memory.similar_examples(task)
        critique = llm.complete(
            f"Оцени черновик ответа по задаче «{task}» на соответствие "
            f"прошлым примерам: {past_examples}.\nЧерновик: {draft}\n"
            "Что исправить? Если нечего, ответь «Без замечаний»."
        )
        if critique.strip().lower().startswith("без замечаний"):
            self.memory.store(task, draft)
            return draft

        revised = llm.complete(
            f"Перепиши ответ с учетом замечания: {critique}\nИсходный ответ: {draft}"
        )
        self.memory.store(task, revised)
        return revised
