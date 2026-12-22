class IncidentClassificationAgent(Agent):
    """Роль L1: определяет тип проблемы и направляет дальше"""
    def act(self, llm, task: str) -> str:
        category = llm.classify(task, labels=["access", "performance", "bug", "other"])
        self.memory.store(task, category)
        return category


class IncidentAnalysisAgent(Agent):
    """Роль L2 (часть 1): ищет готовое решение в базе знаний и SOP"""
    def act(self, llm, task: str) -> str:
        category = task
        candidates = self.tools["knowledge_base"].search(category)
        if not candidates:
            return "ESCALATE"           # готового решения нет – к человеку
        return candidates[0]            # лучший найденный кандидат


class IncidentResolutionAgent(Agent):
    """Роль L2 (часть 2): подтверждает решение или отправляет на доработку"""
    def act(self, llm, task: str) -> str:
        solution = task
        verdict = llm.complete(f"Достаточно ли решение «{solution}» для закрытия тикета?")
        if verdict.strip().lower().startswith("да"):
            return solution
        return "ESCALATE"               # решение сомнительное – к человеку


def human_in_the_loop(context: dict) -> str:
    # Роль L3: человек проверяет и исполняет решение
    print(f"[human-in-the-loop] Требуется проверка по обращению пользователя {context['user_id']}")
    approved_solution = input("Введите подтвержденное решение: ")
    return approved_solution


# Заглушки, чтобы пример запускался целиком — без ключей и внешних сервисов
class AgentMemory:
    def __init__(self): self.items = []
    def recall(self, task): return [r for t, r in self.items if t == task]
    def similar_examples(self, task): return [r for _, r in self.items][:3]
    def store(self, task, result): self.items.append((task, result))


class KnowledgeBase:
    def search(self, c): return {"performance": ["Проверить индексы отчета, SOP-22"]}.get(c, [])


class StubLLM:
    def classify(self, text, labels): return "performance" if "отчет" in text.lower() else labels[-1]
    def complete(self, prompt): return "Да, решение достаточно"


# Конвейер ролей L1 -> L2 -> L2; на любом «ESCALATE» подключается человек
def handle_incident(text, user_id, llm, agents):
    payload = text
    for agent in agents:
        payload = agent.act(llm, payload)
        if payload == "ESCALATE":
            return human_in_the_loop({"user_id": user_id})
    return payload


if __name__ == "__main__":
    memory, llm, kb = AgentMemory(), StubLLM(), KnowledgeBase()
    agents = [
        IncidentClassificationAgent("classification", "L1", "it_support", {}, [], memory),
        IncidentAnalysisAgent("analysis", "L2", "it_support", {"knowledge_base": kb}, ["KB"], memory),
        IncidentResolutionAgent("resolution", "L2", "it_support", {}, [], memory),
    ]
    print(handle_incident("У меня не открывается отчет в CRM", "u-4821", llm, agents))
