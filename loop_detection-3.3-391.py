import hashlib
import re


class LoopDetectedError(Exception):
    pass


class BudgetExceededError(Exception):
    pass


class LoopAndBudgetGuard:
    """Двухуровневая защита: точное обнаружение повторов
    (включая мягкое сравнение через нормализацию аргументов)
    и жесткий бюджет на число шагов и стоимость сессии."""

    def __init__(self, loop_window=6, loop_threshold=3,
                 max_steps=25, max_cost_usd=2.0):
        self.loop_window = loop_window
        self.loop_threshold = loop_threshold
        self.max_steps = max_steps
        self.max_cost_usd = max_cost_usd

        self._call_signatures = []
        self._result_hashes = []
        self._steps_done = 0
        self._cost_spent = 0.0

    def _normalize(self, text: str) -> str:
        # Убираем числа, даты и похожие на идентификаторы токены,
        # чтобы вызовы с чуть разными, но по сути одинаковыми
        # аргументами схлопывались в одну сигнатуру.


        text = re.sub(r"[0-9a-fA-F]{8,}", "<id>", text)
        text = re.sub(r"\d+", "<num>", text)
        return text.strip().lower()

    def _hash(self, text: str) -> str:
        return hashlib.sha256(self._normalize(text).encode()).hexdigest()

    def check_before_call(self, tool_name: str, arguments: dict):
        signature = self._hash(f"{tool_name}:{arguments}")
        self._call_signatures.append(signature)
        recent = self._call_signatures[-self.loop_window:]
        if recent.count(signature) >= self.loop_threshold:
            raise LoopDetectedError(
                f"Действие '{tool_name}' с похожими аргументами повторяется "
                f"{recent.count(signature)} раз за последние {self.loop_window} шагов"
            )

        self._steps_done += 1
        if self._steps_done > self.max_steps:
            raise BudgetExceededError(
                f"Превышен лимит шагов сессии: {self._steps_done} > {self.max_steps}"
            )

    def check_after_result(self, result: str, step_cost_usd: float = 0.0):
        result_hash = self._hash(result)
        self._result_hashes.append(result_hash)
        recent = self._result_hashes[-self.loop_window:]
        if recent.count(result_hash) >= self.loop_threshold:
            raise LoopDetectedError(
                "Несколько последних шагов вернули по сути один и тот же "
                "результат — агент, вероятно, топчется на месте"
            )

        self._cost_spent += step_cost_usd
        if self._cost_spent > self.max_cost_usd:
            raise BudgetExceededError(
                f"Превышен денежный бюджет сессии: "
                f"${self._cost_spent:.2f} > ${self.max_cost_usd:.2f}"
            )


if __name__ == "__main__":
    guard = LoopAndBudgetGuard(loop_window=4, loop_threshold=3)

    # Три вызова поиска с чуть разными, но по сути одинаковыми
    # запросами — сработает нормализация чисел/идентификаторов.
    queries = ["заказ 10293", "заказ 88213", "заказ 55012"]
    try:
        for q in queries:
            guard.check_before_call("lookup_order", {"query": q})
            guard.check_after_result("заказ не найден в базе")
        print("Цикл не пойман — но не должно быть так после третьего вызова")
    except LoopDetectedError as e:
        print("Пойман цикл:", e)
