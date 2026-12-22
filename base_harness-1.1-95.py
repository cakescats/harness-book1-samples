import anthropic

# 1. Определяем инструмент
TOOLS = [
    {
        "name": "fetch_server_logs",
        "description": "Получить последние системные ошибки с указанного сервера.",
        "input_schema": {
            "type": "object",
            "properties": {
                "server_id": {
                    "type": "string",
                    "description": "Идентификатор сервера, например 'db-master' или 'web-node-1'"
                }
            },
            "required": ["server_id"]
        }
    }
]


# 2. Локальная функция
def fetch_server_logs(server_id: str) -> str:
    print(f"\n   [ХАРНЕСС]: Выполняю запрос к серверу '{server_id}'...")
    try:
        if server_id != "db-master":
            raise ConnectionError(f"Хост {server_id} недоступен (Timeout).")
        return "CRITICAL ERROR 500: Out of memory at line 42 in query.sql"
    except Exception as e:
        return f"SYSTEM FAILURE: {str(e)}"


# 3. Базовый оркестрационный цикл
def run_harness(prompt: str):
    # Клиент автоматически подтянет ключ из os.environ.get("ANTHROPIC_API_KEY")
    client = anthropic.Anthropic()

    messages = [{"role": "user", "content": prompt}]
    print(f"[ПОЛЬЗОВАТЕЛЬ]: {prompt}")

    while True:
        response = client.messages.create(
            model="claude-sonnet-5",  # Используем актуальный алиас
            max_tokens=1024,
            tools=TOOLS,
            messages=messages
        )

        # Сохраняем полный ответ модели (включая текст и блоки вызова инструментов)
        messages.append({"role": "assistant", "content": response.content})

        # Выводим текстовые рассуждения модели, если они есть
        for block in response.content:
            if block.type == "text":
                print(f"\n[АГЕНТ - МЫСЛИ]: {block.text}")

        # Обработка вызова инструментов
        if response.stop_reason == "tool_use":
            # ВАЖНО: Создаем единый массив для всех результатов инструментов
            tool_results = []

            for block in response.content:
                if block.type == "tool_use":
                    if block.name == "fetch_server_logs":
                        # Харнесс физически выполняет действие
                        raw_result = fetch_server_logs(block.input["server_id"])

                        # Упаковываем результат конкретного вызова
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": raw_result
                        })
                    else:
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "is_error": True,
                            "content": f"Неизвестный инструмент: {block.name}"
                        })

            # Возвращаем все результаты модели ОДНИМ сообщением от пользователя
            messages.append({
                "role": "user",
                "content": tool_results
            })

            # Идем на следующий круг, чтобы модель обработала результаты
            continue

        elif response.stop_reason == "end_turn":
            # Если финальный ответ не был выведен в цикле выше
            print("\n[ХАРНЕСС]: Завершение работы. Цикл окончен.")
            break

        else:
            print(f"\n[ХАРНЕСС]: Остановка по неизвестной причине: {response.stop_reason}")
            break


if __name__ == "__main__":
    initial_task = "Проверь логи на сервере web-node-1. Если там ошибка, проверь db-master."
    run_harness(initial_task)
