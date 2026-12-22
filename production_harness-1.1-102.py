def run_production_harness(prompt: str):
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": prompt}]

    print(f"[ПОЛЬЗОВАТЕЛЬ]: {prompt}")

    iteration = 0
    MAX_ITERATIONS = 30  # Глобальный предохранитель от бесконечных циклов

    while iteration < MAX_ITERATIONS:
        iteration += 1

        # 1. Защита контекста перед отправкой в модель (Скользящее окно)
        messages = compress_history(messages, max_turns=8)

        response = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=1024,
            tools=TOOLS,
            messages=messages
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "tool_use":
            tool_results = []

            for block in response.content:
                if block.type == "tool_use":
                    if block.name == "fetch_server_logs":
                        # Получаем сырые данные от среды
                        raw_result = fetch_server_logs(block.input["server_id"])

                        # 2. Усечение наблюдений (Защита от переполнения токенами)
                        safe_result = truncate_observation(raw_result, max_chars=1000)

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": safe_result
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
            print("\n[ЗАВЕРШЕНО УСПЕШНО]")
            break

    # Обработка аварийного сценария
    if iteration >= MAX_ITERATIONS:
        print("\n[КРИТИЧЕСКАЯ ОШИБКА]: Агент превысил лимит итераций и был остановлен харнессом.")
