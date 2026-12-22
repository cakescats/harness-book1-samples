import random
import time
import functools


class RetryableError(Exception):
    """Ошибка, при которой имеет смысл повторить попытку:
    временная сетевая проблема, перегрузка сервера, истечение
    таймаута по причине, не связанной с корректностью запроса."""
    pass


class NonRetryableError(Exception):
    """Ошибка, при которой повтор либо бессмысленен (запрос
    сформирован некорректно и всегда будет отклонен), либо
    опасен (операция не идемпотентна и уже могла быть применена)."""
    pass


def with_retry(max_attempts=5, base_delay=0.5, max_delay=20.0, jitter=0.3):
    """Декоратор экспоненциальных повторов с джиттером.

    max_attempts — сколько всего попыток сделать, включая первую.
    base_delay — задержка перед второй попыткой, в секундах.
    max_delay — потолок, выше которого задержка не растет.
    jitter — доля случайного отклонения от расчетной задержки
    (0.3 значит плюс-минус 30 процентов), нужна для того, чтобы
    много одновременно упавших вызовов не синхронизировались
    и не создавали повторную волну нагрузки все разом.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while True:
                attempt += 1
                try:
                    return func(*args, **kwargs)
                except NonRetryableError:
                    # Неповторяемую ошибку пробрасываем сразу,
                    # без единой лишней попытки.
                    raise
                except RetryableError as e:
                    if attempt >= max_attempts:
                        # Попытки исчерпаны — пробрасываем исходную
                        # ошибку, а не глотаем ее молча. Вызывающий
                        # код (в частности, механизм отката состояния
                        # из следующего раздела) должен знать, что
                        # шаг в итоге не выполнился.
                        raise
                    delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
                    delay = delay * (1 + random.uniform(-jitter, jitter))
                    print(
                        f"[Retry] Попытка {attempt} для {func.__name__} "
                        f"неудачна ({e}), повтор через {delay:.2f}с"
                    )
                    time.sleep(delay)
        return wrapper
    return decorator


# Пример использования на инструменте, который отказывает
# первые два раза подряд, а на третий раз отвечает успешно —
# типичная имитация кратковременной сетевой нестабильности.
_attempt_counter = {"n": 0}

@with_retry(max_attempts=4, base_delay=0.3)
def search_external_api(query: str) -> str:
    _attempt_counter["n"] += 1
    if _attempt_counter["n"] < 3:
        raise RetryableError("сервер временно недоступен, код 503")
    return f"результаты по запросу: {query}"


if __name__ == "__main__":
    result = search_external_api("курс евро к доллару")
    print("Итоговый результат:", result)
