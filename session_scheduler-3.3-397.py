import heapq
import itertools


class AgentTask:
    """Одна сессия агента с точки зрения планировщика: не сама
    логика агента, а обертка, которая позволяет выполнять ее
    шагами и отслеживать прогресс и приоритет."""

    def __init__(self, name, priority, step_func, max_steps=20):
        self.name = name
        self.priority = priority  # меньше число — выше приоритет
        self.step_func = step_func
        self.max_steps = max_steps
        self.steps_done = 0
        self.finished = False


class Scheduler:
    """Приоритетный планировщик с ограничением параллелизма.
    Выполняет активные задачи короткими квантами по одному шагу,
    что не дает одной долгой сессии монополизировать ресурсы
    между проверками приоритета."""

    def __init__(self, max_concurrent=3):
        self.max_concurrent = max_concurrent
        self._counter = itertools.count()  # для устойчивой сортировки при равном приоритете
        self._queue = []

    def add_task(self, task: AgentTask):
        heapq.heappush(self._queue, (task.priority, next(self._counter), task))

    def run(self):
        active = []
        while self._queue or active:
            # Добираем в активный пул задачи с наивысшим приоритетом,
            # пока есть свободные слоты параллелизма.
            while self._queue and len(active) < self.max_concurrent:
                _, _, task = heapq.heappop(self._queue)
                active.append(task)

            still_active = []
            for task in active:
                if task.finished:
                    continue
                result = task.step_func(task)
                task.steps_done += 1
                print(f"[{task.name}] шаг {task.steps_done}: {result}")
                if result == "done" or task.steps_done >= task.max_steps:
                    task.finished = True
                    print(f"[{task.name}] завершена")
                else:
                    still_active.append(task)
            active = still_active


def make_toy_step(total_steps):
    """Имитация агента, которому нужно ровно total_steps шагов,
    чтобы завершить задачу — для демонстрации чередования сессий."""
    state = {"n": 0}
    def step(task):
        state["n"] += 1
        return "done" if state["n"] >= total_steps else "working"
    return step


if __name__ == "__main__":
    scheduler = Scheduler(max_concurrent=2)

    # Интерактивный запрос пользователя — высокий приоритет (1),
    # короткая задача.
    scheduler.add_task(AgentTask("interactive_user_query", priority=1,
                                   step_func=make_toy_step(2)))

    # Фоновая пакетная задача — низкий приоритет (5), длинная.
    scheduler.add_task(AgentTask("nightly_batch_report", priority=5,
                                   step_func=make_toy_step(4)))

    # Еще один интерактивный запрос — тоже высокий приоритет,
    # поступивший чуть позже первого.
    scheduler.add_task(AgentTask("interactive_user_query_2", priority=1,
                                   step_func=make_toy_step(2)))

    scheduler.run()
