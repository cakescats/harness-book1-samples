import re

import anthropic

client = anthropic.Anthropic()


def llm_generate(messages):
    """Один вызов модели: системная инструкция отдельно, диалог — списком."""
    reply = client.messages.create(
        model="claude-sonnet-5",
        max_tokens=4096,
        stop_sequences=["Observation:"],
        system=messages[0]["content"],
        messages=messages[1:],
    )
    return next((b.text for b in reply.content if b.type == "text"), "")


def react_agent(prompt, available_tools, max_steps=10):
    system_prompt = (
        f"Ты агент. Твои инструменты: {', '.join(available_tools)}. Используй формат:\n"
        "Thought: мысль\n"
        "Action: имя_инструмента(параметр)\n"
        "Observation: результат\n"
        "Для завершения используй Action: finish(ответ)"
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ]

    for step in range(max_steps):
        response = llm_generate(messages)
        print(response)
        messages.append({"role": "assistant", "content": response})

        action_match = re.search(r"Action:\s*(\w+)\((.*)\)\s*$", response, re.MULTILINE)
        if not action_match:
            messages.append({"role": "user", "content": "Ошибка формата. Ожидается Action: инструмент(аргумент)"})
            continue

        tool_name, tool_arg = action_match.groups()
        tool_name = tool_name.strip()

        if tool_name == "finish":
            return tool_arg.strip()

        if tool_name in available_tools:
            observation = available_tools[tool_name](tool_arg.strip())
            messages.append({"role": "user", "content": f"Observation: {observation}"})
        else:
            messages.append({"role": "user", "content": f"Observation: Инструмент {tool_name} не найден."})

    return "Достигнут лимит шагов"
