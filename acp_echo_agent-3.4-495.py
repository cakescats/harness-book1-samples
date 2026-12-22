# minimal_acp_agent.py
# pip install agent-client-protocol   (модуль импортируется как acp)
import asyncio

import acp
from acp.schema import AgentMessageChunk, TextContentBlock
from acp.schema import InitializeResponse, PromptResponse
from acp.schema import NewSessionResponse

class EchoAgent:
    def __init__(self, connection):
        # Соединение передает сам run_agent. Через него агент обращается
        # к клиенту: читает файлы и отправляет обновления сессии.
        self.connection = connection

    async def initialize(self, protocol_version, **kwargs):
        return InitializeResponse(protocol_version=protocol_version)

    async def new_session(self, cwd, **kwargs):
        return NewSessionResponse(session_id="demo-session")

    async def prompt(self, session_id, prompt, **kwargs):
        user_text = " ".join(b.text for b in prompt if b.type == "text")

        # Файл в промпте приходит ссылкой: содержимое запрашиваем у клиента,
        # потому что файлами владеет он, а не агент.
        file_preview = ""
        links = [b for b in prompt if b.type == "resource_link"]
        if links:
            result = await self.connection.read_text_file(
                session_id=session_id, path=links[0].uri.removeprefix("file://")
            )
            file_preview = result.content[:200]

        await self.connection.session_update(
            session_id=session_id,
            update=AgentMessageChunk(
                session_update="agent_message_chunk",
                content=TextContentBlock(
                    type="text",
                    text=f"Понял запрос: {user_text}\nНачало файла: {file_preview}",
                ),
            ),
        )
        return PromptResponse(stop_reason="end_turn")

if __name__ == "__main__":
    asyncio.run(acp.run_agent(lambda connection: EchoAgent(connection)))
