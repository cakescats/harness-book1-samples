from langchain.agents import create_agent
from langchain.tools import tool

researcher = create_agent(model="anthropic:claude-sonnet-5-5", tools=[])


@tool("research", description="Изучить тему и вернуть выводы")
def call_research(query: str) -> str:
    result = researcher.invoke(
        {"messages": [{"role": "user", "content": query}]}
    )
    return result["messages"][-1].text


coordinator = create_agent(
    model="anthropic:claude-sonnet-5-5", tools=[call_research]
)


result = coordinator.invoke(
    {"messages": [{"role": "user", "content": "Изучи LangGraph Send"}]}
)


print(result["messages"][-1].text)
