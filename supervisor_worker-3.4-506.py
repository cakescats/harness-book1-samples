import anthropic


# 1. Функция Подчиненного агента (Worker)
# Для простоты это одноразовый вызов, но в реальной системе
# это мог бы быть полноценный цикл с доступом к терминалу.
def run_worker_agent(instruction: str) -> str:
    print(f"\n   [SUB-AGENT В РАБОТЕ]: Получена задача -> {instruction}")
    client = anthropic.Anthropic()

    # Жесткий системный промпт отсекает галлюцинации и вежливость
    system_prompt = """Ты – Агент-Исполнитель. Твоя задача – строго выполнять технические инструкции.
Не пиши вступлений, не здоровайся. Возвращай только готовый код или запрашиваемый артефакт."""

    response = client.messages.create(
        model="claude-sonnet-5",  # Worker может использовать ту же или более дешевую модель
        max_tokens=1500,
        system=system_prompt,
        messages=[{"role": "user", "content": instruction}]
    )

    result = next(block.text for block in response.content if block.type == "text")
    print("   [SUB-AGENT ВЫПОЛНИЛ ЗАДАЧУ]")
    return result


# 2. Описание Рабочего агента как инструмента (Tool) для Оркестратора
DELEGATE_TOOL = {
    "name": "delegate_task",
    "description": "Делегировать техническую задачу узкоспециализированному Агенту-Исполнителю.",
    "input_schema": {
        "type": "object",
        "properties": {
            "instruction": {
                "type": "string",
                "description": "Максимально подробная инструкция для исполнителя (что сделать, какой формат вернуть)."
            }
        },
        "required": ["instruction"]
    }
}


# 3. Оркестратор (Supervisor)
def run_supervisor(global_task: str):
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": global_task}]

    system_prompt = """Ты – Главный Агент-Оркестратор. Твоя задача – разбить сложную проблему пользователя
на шаги и делегировать их выполнение через инструмент delegate_task.
Сам ты код НЕ ПИШЕШЬ. Когда все подзадачи выполнены, собери результаты исполнителей и выдай финальный ответ."""

    print(f"[ПОЛЬЗОВАТЕЛЬ]: {global_task}")

    while True:
        response = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=2000,
            system=system_prompt,
            tools=[DELEGATE_TOOL],
            messages=messages
        )

        messages.append({"role": "assistant", "content": response.content})

        # Печатаем мысли Оркестратора
        for block in response.content:
            if block.type == "text":
                print(f"\n[МЫСЛИ ОРКЕСТРАТОРА]: {block.text.strip()}")

        if response.stop_reason == "tool_use":
            tool_results = []

            for block in response.content:
                if block.type == "tool_use":
                    if block.name == "delegate_task":
                        # Харнесс перехватывает вызов и поднимает Worker-агента
                        worker_result = run_worker_agent(block.input["instruction"])

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": worker_result
                        })
                    else:
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "is_error": True,
                            "content": f"Неизвестный инструмент: {block.name}"
                        })

            messages.append({
                "role": "user",
                "content": tool_results
            })
            continue

        elif response.stop_reason == "end_turn":
            # Финальный ответ уже выведен в блоке "МЫСЛИ ОРКЕСТРАТОРА"
            print("\n[СИСТЕМА]: Мультиагентный пайплайн завершен.")
            break
        else:
            print(f"\n[СИСТЕМА]: Остановка по причине {response.stop_reason}")
            break


# Запуск системы
if __name__ == "__main__":
    task = "Напиши функцию на Python для генерации паролей, а затем напиши для нее 2 unit-теста с использованием pytest."
    run_supervisor(task)
