import concurrent.futures
import copy
import hashlib
import random
import re
import time


class RetryableError(Exception):
    pass


class NonRetryableError(Exception):
    pass


class StepTimeoutError(Exception):
    pass


class LoopDetectedError(Exception):
    pass


class BudgetExceededError(Exception):
    pass


class AgentRuntime:
    """Единый контур надежности вокруг цикла агента: ретраи с
    экспоненциальной задержкой, таймаут на вызов инструмента,
    откат состояния при сбое цепочки действий, обнаружение
    циклов и бюджет шагов и стоимости на всю сессию."""

    def __init__(self, initial_state,
                 max_retries=3, base_delay=0.3, max_delay=10.0,
                 step_timeout=5.0,
                 loop_window=6, loop_threshold=3,
                 max_steps=25, max_cost_usd=2.0):
        self.state = copy.deepcopy(initial_state)

        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.step_timeout = step_timeout

        self.loop_window = loop_window
        self.loop_threshold = loop_threshold
        self.max_steps = max_steps
        self.max_cost_usd = max_cost_usd

        self._call_signatures = []
        self._steps_done = 0
        self._cost_spent = 0.0

        self._snapshots = []
        self._compensations = []

    # --- откат состояния (см. раздел «Откат состояния») ---

    def checkpoint(self):
        """Зафиксировать состояние перед началом цепочки действий,
        которую в случае сбоя нужно будет откатить целиком."""
        self._snapshots.append(copy.deepcopy(self.state))

    def commit(self):
        """Цепочка завершена успешно — снимок и компенсации больше не нужны."""
        if self._snapshots:
            self._snapshots.pop()
        self._compensations.clear()

    def register_compensation(self, name, func, args):
        self._compensations.append((name, func, args))

    def rollback(self):
        while self._compensations:
            name, func, args = self._compensations.pop()
            print(f"[Runtime] Компенсирую: {name}")
            try:
                func(*args)
            except Exception as e:
                print(f"[Runtime] КРИТИЧНО: компенсация '{name}' не удалась: {e}")
        if self._snapshots:
            self.state = self._snapshots.pop()

    # --- обнаружение циклов и бюджет (см. соответствующий раздел) ---

    def _normalize(self, text: str) -> str:
        return re.sub(r"\d+", "<num>", text).strip().lower()

    def _check_loop_and_budget(self, action_signature):
        sig_hash = hashlib.sha256(self._normalize(action_signature).encode()).hexdigest()
        self._call_signatures.append(sig_hash)
        recent = self._call_signatures[-self.loop_window:]
        if recent.count(sig_hash) >= self.loop_threshold:
            raise LoopDetectedError(f"Действие '{action_signature}' повторяется слишком часто")

        self._steps_done += 1
        if self._steps_done > self.max_steps:
            raise BudgetExceededError(f"Превышен лимит шагов: {self._steps_done} > {self.max_steps}")

    # --- таймаут (см. раздел «Таймауты и бюджеты времени») ---

    def _call_with_timeout(self, func, args, kwargs):
        # Без with: выход из блока вызывает shutdown(wait=True) и ждет
        # зависший вызов. Прервать чужой поток нельзя, поэтому просто
        # перестаем его ждать.
        executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        future = executor.submit(func, *args, **kwargs)
        try:
            result = future.result(timeout=self.step_timeout)
            executor.shutdown(wait=False)
            return result
        except concurrent.futures.TimeoutError:
            executor.shutdown(wait=False)
            raise StepTimeoutError(f"{func.__name__} превысил лимит {self.step_timeout}с")

    # --- главный метод: один полностью защищенный шаг ---

    def execute_step(self, action_signature, func, *args, step_cost_usd=0.0, **kwargs):
        """Выполнить один шаг агента под защитой всех механизмов
        сразу. action_signature — человекочитаемое описание
        действия для детектора циклов, не обязательно совпадающее
        с именем функции. step_cost_usd — приблизительная стоимость
        шага для бюджетного контроля."""
        self._check_loop_and_budget(action_signature)

        attempt = 0
        while True:
            attempt += 1
            try:
                result = self._call_with_timeout(func, args, kwargs)
                self._cost_spent += step_cost_usd
                if self._cost_spent > self.max_cost_usd:
                    raise BudgetExceededError(
                        f"Превышен денежный бюджет: "
                        f"${self._cost_spent:.2f} > ${self.max_cost_usd:.2f}"
                    )
                return result
            except NonRetryableError:
                raise
            except RetryableError as e:
                if attempt >= self.max_retries:
                    raise
                delay = min(self.max_delay, self.base_delay * (2 ** (attempt - 1)))
                delay *= 1 + random.uniform(-0.2, 0.2)
                print(f"[Runtime] Повтор {attempt} для '{action_signature}' "
                      f"({e}), задержка {delay:.3f}с")
                time.sleep(delay)


if __name__ == "__main__":
    # Полный сценарий из примеров предыдущих разделов, собранный
    # в одном рантайме: поиск с временным сетевым сбоем,
    # затем цепочка бронирования, падающая на втором шаге
    # неповторяемой ошибкой и откатывающая первый шаг.

    flaky = {"n": 0}
    def search_tool(query):
        flaky["n"] += 1
        if flaky["n"] < 2:
            raise RetryableError("временная сетевая ошибка")
        return f"результаты по запросу: {query}"

    def book_hotel(hotel_id):
        return f"отель {hotel_id} забронирован"

    def cancel_hotel(hotel_id):
        print(f"[Компенсация] отмена отеля {hotel_id}")

    def book_flight(flight_id):
        raise NonRetryableError("платежная система авиакомпании отклонила запрос")

    runtime = AgentRuntime({"trip": {}}, step_timeout=2.0)

    result = runtime.execute_step("search:погода", search_tool,
                                   "погода в Москве", step_cost_usd=0.01)
    print("Результат поиска:", result)

    runtime.checkpoint()
    try:
        r = runtime.execute_step("book:hotel:H100", book_hotel, "H100", step_cost_usd=0.02)
        print(r)
        runtime.register_compensation("book_hotel", cancel_hotel, ("H100",))

        runtime.execute_step("book:flight:F200", book_flight, "F200", step_cost_usd=0.02)
        runtime.commit()
    except Exception as e:
        print("Цепочка бронирования прервана:", e)
        runtime.rollback()

    print("Финальное состояние:", runtime.state)
    print("Потрачено шагов:", runtime._steps_done,
          "стоимость: $", round(runtime._cost_spent, 3))
