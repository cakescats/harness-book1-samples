from langfuse import observe
import anthropic

# Декоратор @observe автоматически создает Span (отрезок времени) в дереве трейса
@observe()
def execute_tool(tool_name: str, arguments: dict) -> str:
    """Физическое выполнение инструмента"""
    print(f"Выполняю {tool_name}...")
    if tool_name == "get_weather":
        return "В Лондоне дождь, +12"
    return "Инструмент не найден"

# Если функция вызывает LLM, мы передаем параметр as_type="generation",
# чтобы платформа выделила этот узел как обращение к нейросети
@observe(as_type="generation")
def call_agent_llm(messages: list) -> str:
    client = anthropic.Anthropic()

    response = client.messages.create(
        model="claude-sonnet-5",
        max_tokens=4096,
        messages=messages,
    )
    return next((b.text for b in response.content if b.type == "text"), "")

# Это корневая функция, она создает новый Trace (сессию)
@observe()
def run_agent_workflow(user_query: str):
    print(f"Начало обработки: {user_query}")

    # История всегда начинается с реплики пользователя: массив, первый
    # элемент которого имеет роль assistant, API отклонит с ошибкой 400.
    history = [{"role": "user", "content": user_query}]

    # 1. Вызов модели
    llm_thought = call_agent_llm(history)
    history.append({"role": "assistant", "content": llm_thought})

    # 2. Модель решила вызвать инструмент
    tool_result = execute_tool("get_weather", {"city": "London"})

    # 3. Финальный вызов модели
    history.append({
        "role": "user",
        "content": f"Результат инструмента: {tool_result}. Сформируй финальный ответ.",
    })
    final_answer = call_agent_llm(history)

    return final_answer

if __name__ == "__main__":
    # Для работы требуются ключи LANGFUSE_PUBLIC_KEY и LANGFUSE_SECRET_KEY в .env
    result = run_agent_workflow("Какая погода в Лондоне?")
    print(f"Ответ: {result}")
