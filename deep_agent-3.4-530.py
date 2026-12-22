# pip install deepagents langchain-anthropic
from deepagents import create_deep_agent

reviewer = {
    "name": "reviewer",
    "description": "Проверяет код на проблемы безопасности",
    "system_prompt": "Ты ревьюер. Все находки перечисли в итоговом ответе.",
}
agent = create_deep_agent(
    model="anthropic:claude-sonnet-5-5",
    system_prompt="Проверку кода поручай субагенту reviewer.",
    subagents=[reviewer],
)


result = agent.invoke(
    {"messages": [{"role": "user", "content": "Проверь: eval(input())"}]}
)


print(result["messages"][-1].text)
