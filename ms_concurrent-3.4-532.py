import asyncio
from agent_framework import Agent, AgentResponse
from agent_framework.openai import OpenAIChatClient
from agent_framework.orchestrations import ConcurrentBuilder


async def main() -> None:
    client = OpenAIChatClient(model="gpt-6.1-terra")
    experts = [
        Agent(client=client, name="researcher",
              instructions="Собери факты и риски."),
        Agent(client=client, name="marketer",
              instructions="Сформулируй ценность для покупателя."),
        Agent(client=client, name="lawyer",
              instructions="Укажи юридические ограничения."),
    ]
    workflow = ConcurrentBuilder(participants=experts).build()
    result = await workflow.run("Запускаем недорогой электровелосипед.")
    for output in result.get_outputs():
        if isinstance(output, AgentResponse):
            for message in output.messages:
                print(f"[{message.author_name}] {message.text}")

asyncio.run(main())
