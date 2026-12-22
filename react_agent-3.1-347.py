import json
import re
import urllib.request


def calculate(expression):
    try:
        # ВНИМАНИЕ: eval() с полностью открытыми builtins небезопасен.
        # Здесь builtins явно отключены, чтобы ограничить доступ к системным функциям,
        # но для продакшена лучше использовать безопасный парсер выражений (например, `numexpr` или `asteval`).
        return str(eval(expression, {"__builtins__": None}))
    except Exception as e:
        return f"Ошибка вычислений: {str(e)}"


def search_database(query):
    db = {
        "проект альфа": "Проект Альфа - это разработка нового квантового процессора. Бюджет - 5 миллионов долларов.",
        "проект бета": "Проект Бета - разработка системы автономного вождения. Статус - приостановлен.",
    }
    query_lower = query.lower()
    for key, val in db.items():
        if key in query_lower:
            return val
    return "Информация по запросу не найдена."


tools = {
    "calculate": calculate,
    "search_database": search_database,
}

SYSTEM_PROMPT = """Вы - полезный ассистент, который решает задачи с помощью пошагового процесса размышления и действий.

Вам доступны следующие инструменты:
calculate(expression): Вычисляет математическое выражение. Пример: calculate(2 + 2 * 2)
search_database(query): Ищет информацию о проектах компании. Пример: search_database(проект альфа)

Для работы используйте строго следующий формат вывода:
Thought: Опишите ход ваших мыслей и то, что вам нужно сделать.
Action: Название_инструмента(аргумент)
Observation: Этот шаг будет заполнен автоматически результатом выполнения инструмента. Не пишите его сами.

Когда у вас будет достаточно информации для финального ответа, напишите:
Final Answer: Ваш итоговый ответ пользователю.

Помните, что за один шаг вы можете выполнить только одно действие. Ждите результата Observation после каждого Action."""


def call_llm(messages, api_key, model="gpt-6.2-sol", base_url="https://api.openai.com/v1/chat/completions"):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    data = {
        "model": model,
        "messages": messages
    }
    req = urllib.request.Request(base_url, data=json.dumps(data).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            return res["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Ошибка обращения к API: {str(e)}"


def run_react_agent(user_query, api_key):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]
    max_steps = 5

    for step in range(max_steps):
        response = call_llm(messages, api_key).split("Observation:")[0]
        print(f"--- Шаг {step + 1} ---")
        print(response)
        messages.append({"role": "assistant", "content": response})

        if "Final Answer:" in response:
            print("Агент завершил работу.")
            break

        # Ожидаемый формат: Action: tool_name(аргумент)
        action_match = re.search(r"Action:\s*(\w+)\((.*)\)", response)
        if action_match:
            tool_name = action_match.group(1)
            tool_arg = action_match.group(2).strip("'\"")

            if tool_name in tools:
                print(f"Запуск инструмента {tool_name} с аргументом: {tool_arg}")
                observation = tools[tool_name](tool_arg)
                print(f"Результат (Observation): {observation}")
                messages.append({"role": "user", "content": f"Observation: {observation}"})
            else:
                observation = f"Ошибка: Инструмент {tool_name} не существует."
                messages.append({"role": "user", "content": f"Observation: {observation}"})
        else:
            print("Ошибка: Модель не вызвала инструмент или нарушила формат вывода.")
            break
    else:
        print("Превышено максимальное количество шагов.")
