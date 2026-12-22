import json
import urllib.request
import urllib.error  # Добавлено для корректного перехвата HTTP-ошибок


def get_exchange_rate(pair):
    rates = {
        "USD_EUR": 0.92,
        "USD_GBP": 0.79,
        "USD_JPY": 155.4
    }
    return rates.get(pair, "Валютная пара не найдена")


# Описание инструмента в формате JSON Schema для передачи в API
tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_exchange_rate",
            "description": "Получить текущий курс обмена для заданной валютной пары",
            "parameters": {
                "type": "object",
                "properties": {
                    "pair": {
                        "type": "string",
                        "description": "Валютная пара в формате USD_EUR, USD_GBP или USD_JPY"
                    }
                },
                "required": ["pair"]
            }
        }
    }
]

# Реестр доступных функций в коде
tools_registry = {"get_exchange_rate": get_exchange_rate}


def execute_explicit_tool_loop(user_message, api_key, model="gpt-6.2-sol"):
    messages = [
        {"role": "system", "content": "Вы - финансовый ассистент, использующий инструменты для точных расчетов."},
        {"role": "user", "content": user_message}
    ]

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    max_iterations = 3

    for iteration in range(max_iterations):
        print(f"\nИтерация {iteration + 1}: отправка запроса в LLM")

        payload = {
            "model": model,
            "messages": messages,
            "tools": tools_schema,
            "tool_choice": "auto"
        }

        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers
        )

        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode("utf-8"))
                message = result["choices"][0]["message"]
        except urllib.error.HTTPError as e:
            # Считываем детальное описание ошибки от OpenAI
            error_details = e.read().decode("utf-8")
            print(f"Ошибка API (HTTP {e.code}): {error_details}")
            break
        except Exception as e:
            print(f"Системная ошибка: {str(e)}")
            break

        # Добавляем ответ модели в историю
        messages.append(message)

        # Если модель не запрашивает вызов инструментов, завершаем цикл и выводим ответ
        if not message.get("tool_calls"):
            print("\nЦикл завершен. Финальный ответ модели:")
            print(message.get("content"))
            break

        # Обработка запросов инструментов
        for tool_call in message["tool_calls"]:
            tool_name = tool_call["function"]["name"]
            tool_args = json.loads(tool_call["function"]["arguments"])
            tool_id = tool_call["id"]

            print(f"Модель запросила вызов функции {tool_name} с аргументами {tool_args}")

            if tool_name in tools_registry:
                # Вызываем функцию из реестра по ключу и передаем распакованные аргументы
                tool_output = tools_registry[tool_name](**tool_args)
            else:
                tool_output = f"Ошибка: инструмент {tool_name} не найден"

            print(f"Результат выполнения функции: {tool_output}")

            # Добавляем результат выполнения в историю сообщений с ролью tool
            messages.append({
                "role": "tool",
                "tool_call_id": tool_id,
                "name": tool_name,
                "content": str(tool_output)
            })
