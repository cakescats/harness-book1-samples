import json
import urllib.request


def get_weather(city):
    return f"В городе {city} сейчас 15 градусов тепла, облачно."


def calculate_travel_cost(days):
    try:
        days_int = int(days)
        return f"Стоимость поездки на {days_int} дней составит {days_int * 100} долларов."
    except Exception:
        return "Неверное количество дней."


plan_tools = {
    "get_weather": get_weather,
    "calculate_travel_cost": calculate_travel_cost,
}

PLANNER_PROMPT = """Вы - Планировщик ИИ. Ваша задача - разбить запрос пользователя на список четких последовательных шагов в формате JSON.
Каждый шаг должен быть простым действием. Не пытайтесь сразу решить задачу.

Доступные инструменты для выполнения шагов:
get_weather(city)
calculate_travel_cost(days)

Вы должны вернуть только JSON-массив строк, без какого-либо дополнительного текста или разметки markdown.
Пример вывода: ["Найти погоду в городе Москва", "Рассчитать стоимость поездки на 5 дней"]"""

EXECUTOR_PROMPT = """Вы - Исполнитель ИИ. Вам даны текущий шаг плана, результаты предыдущих шагов и доступные инструменты.
Ваша задача - решить текущий шаг плана.

Доступные инструменты:
get_weather(city)
calculate_travel_cost(days)

Если для выполнения шага требуется вызвать инструмент, напишите команду в формате: TOOL: имя_инструмента(аргумент).
Если инструмент не требуется, просто напишите ответ на этот шаг.

Результаты предыдущих шагов:
{history}

Текущий шаг: {step}"""


def call_llm_plain(prompt, api_key, model="gpt-6.2-sol"):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}]
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(data).encode("utf-8"),
        headers=headers
    )
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            return res["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Ошибка: {str(e)}"


def run_plan_and_execute(user_query, api_key):
    print("Создание плана...")
    planner_response = call_llm_plain(f"{PLANNER_PROMPT}\n\nЗапрос пользователя: {user_query}", api_key)

    try:
        plan = json.loads(planner_response.strip())
    except Exception:
        print("Не удалось распарсить план. Модель вернула:", planner_response)
        return

    print("Полученный план:")
    for idx, step in enumerate(plan):
        print(f"{idx + 1}. {step}")

    history = []
    for idx, step in enumerate(plan):
        print(f"\nВыполнение шага {idx + 1}: {step}")
        prompt = EXECUTOR_PROMPT.format(history="\n".join(history), step=step)
        executor_response = call_llm_plain(prompt, api_key)

        if executor_response.startswith("TOOL:"):
            try:
                tool_call = executor_response.replace("TOOL:", "").strip()
                tool_name = tool_call.split("(")[0]
                tool_arg = tool_call.split("(")[1].replace(")", "").strip("'\"")

                if tool_name in plan_tools:
                    result = plan_tools[tool_name](tool_arg)
                    print(f"Вызван инструмент {tool_name}. Результат: {result}")
                    history.append(f"Шаг: {step} -> Вызван {tool_name}({tool_arg}) -> Результат: {result}")
                else:
                    print(f"Инструмент {tool_name} не найден.")
                    history.append(f"Шаг: {step} -> Ошибка: инструмент {tool_name} не найден.")
            except Exception as e:
                print("Ошибка парсинга вызова инструмента:", e)
                history.append(f"Шаг: {step} -> Ошибка выполнения.")
        else:
            print(f"Ответ исполнителя: {executor_response}")
            history.append(f"Шаг: {step} -> Ответ: {executor_response}")

    print("\nВсе шаги выполнены. Итоговая история:")
    for h in history:
        print(h)
