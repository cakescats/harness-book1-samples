def compress_history(messages: list, max_turns: int = 10) -> list:
    """
    Очищает историю диалога, оставляя оригинальный запрос
    и несколько последних ходов агента, сохраняя чередование ролей.
    """
    # Если история короче лимита, компрессия не требуется
    if len(messages) <= max_turns:
        return messages

    # Индекс 0 – это всегда оригинальная задача (user). Это наш якорь.
    anchored_prompt = messages[0]

    # Берем срез последних сообщений
    recent_history = messages[-max_turns:]

    # Важнейшая проверка структуры API.
    # Так как anchored_prompt имеет роль 'user', следующее за ним сообщение
    # в итоговом массиве ОБЯЗАНО иметь роль 'assistant'.
    if recent_history[0]["role"] == "user":
        # Если срез попал на сообщение пользователя, мы сдвигаем окно на один шаг,
        # чтобы первым элементом среза стал ответ ассистента.
        recent_history = messages[-(max_turns - 1):]

    print(f"\n[ХАРНЕСС]: Очистка памяти. Удалено старых сообщений: {len(messages) - len(recent_history) - 1}")

    return [anchored_prompt] + recent_history
