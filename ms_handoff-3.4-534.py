import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
from agent_framework.orchestrations import (

    HandoffAgentUserRequest,
    HandoffBuilder,
)


async def main() -> None:
    client = OpenAIChatClient(model="gpt-6.1-terra")

    def make(name: str, instructions: str) -> Agent:
        return Agent(client=client, name=name, instructions=instructions,
                     require_per_service_call_history_persistence=True)
    triage = make("triage_agent", "Направь клиента к нужному специалисту.")
    refund = make("refund_agent", "Ты оформляешь возвраты.")
    order = make("order_agent", "Ты отвечаешь про доставку.")
    workflow = (
        HandoffBuilder(name="support", participants=[triage, refund, order])
        .with_start_agent(triage)
        .build()
    )
    events = await workflow.run("Заказ 1234 приехал поврежденным.")
    while True:
        pending = [e for e in events if e.type == "request_info"
                   and isinstance(e.data, HandoffAgentUserRequest)]
        if not pending:
            break
        for event in pending:
            for message in event.data.agent_response.messages:
                if message.text:
                    print(f"{message.author_name}: {message.text}")
        text = input("Вы (пустая строка для выхода): ")
        events = await workflow.run(responses={
            e.request_id: HandoffAgentUserRequest.create_response(text)
            if text else HandoffAgentUserRequest.terminate()
            for e in pending
        })

asyncio.run(main())
