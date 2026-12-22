# pip install langchain langchain-anthropic
from langchain.agents import create_agent


def get_order_status(order_id: str) -> str:
    """Вернуть статус заказа по его номеру."""
    return f"Заказ {order_id}: передан в доставку."


agent = create_agent(
    model="anthropic:claude-sonnet-5-5",
    tools=[get_order_status],
    system_prompt="Ты вежливый оператор интернет-магазина.",
)


result = agent.invoke(
    {"messages": [{"role": "user", "content": "Где мой заказ 1234?"}]}
)


print(result["messages"][-1].text)
