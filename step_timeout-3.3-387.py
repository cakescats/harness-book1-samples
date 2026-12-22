import concurrent.futures


class StepTimeoutError(Exception):
    """Вызов инструмента не завершился за отведенное время.
    Важно: это не означает, что операция гарантированно не
    выполнилась — она могла успеть примениться уже после того,
    как харнесс перестал ее ждать. См. раздел про идемпотентность."""
    pass


def run_with_timeout(func, args=(), kwargs=None, timeout_seconds=5.0):
    """Кроссплатформенная обертка таймаута через отдельный поток.
    В отличие от signal.alarm, работает в Windows и внутри
    вложенных потоков, но не может принудительно прервать сам
    зависший вызов — только перестать его ждать."""
    kwargs = kwargs or {}
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    future = executor.submit(func, *args, **kwargs)
    try:
        result = future.result(timeout=timeout_seconds)
        executor.shutdown(wait=False)
        return result
    except concurrent.futures.TimeoutError:
        executor.shutdown(wait=False)
        raise StepTimeoutError(
            f"Вызов {func.__name__} не завершился за {timeout_seconds} секунд"
        )


# Пример: инструмент, который иногда отвечает быстро, а иногда
# зависает дольше разумного предела ожидания.
import time

def slow_search_tool(query, delay):
    time.sleep(delay)
    return f"результаты по запросу '{query}'"


if __name__ == "__main__":
    fast = run_with_timeout(slow_search_tool, args=("погода",), kwargs={"delay": 0.2}, timeout_seconds=2.0)
    print("Быстрый вызов:", fast)

    try:
        run_with_timeout(slow_search_tool, args=("курс валют",), kwargs={"delay": 5.0}, timeout_seconds=1.0)
    except StepTimeoutError as e:
        print("Пойман таймаут:", e)
