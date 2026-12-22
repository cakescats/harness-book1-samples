# pip install agent-framework
import asyncio
from agent_framework import Agent, tool
from agent_framework.openai import OpenAIChatClient


@tool(approval_mode="never_require")
def get_order_status(order_id: str) -> str:
    """Вернуть статус заказа по его номеру."""
    return f"Заказ {order_id}: передан в доставку."


async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(model="gpt-6.1-terra"),  # нужен OPENAI_API_KEY
        instructions="Ты вежливый оператор интернет-магазина.",
        tools=[get_order_status],
    )
    print(await agent.run("Где мой заказ 1234?"))

asyncio.run(main())
