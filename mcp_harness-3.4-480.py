import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import anthropic


async def run_mcp_agent():
    # 1. Настраиваем параметры запуска стороннего MCP-сервера
    server_params = StdioServerParameters(
        command="uvx",
        args=["mcp-server-fetch"]
    )

    # 2. Поднимаем процесс сервера и устанавливаем связь
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Инициализируем сессию протокола
            await session.initialize()

            # 3. ЗАПРАШИВАЕМ ИНСТРУМЕНТЫ У СЕРВЕРА
            # Сервер сам вернет JSON-схемы (у Fetch это инструмент fetch)
            mcp_tools = await session.list_tools()

            # Конвертируем формат MCP в формат Anthropic API
            anthropic_tools = [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.input_schema
                }
                for tool in mcp_tools.tools
            ]

            print(f"[ХАРНЕСС]: Загружено инструментов из MCP: {len(anthropic_tools)}")

            # 4. Передаем инструменты в модель
            client = anthropic.AsyncAnthropic()
            response = await client.messages.create(
                model="claude-sonnet-5",
                max_tokens=1000,
                tools=anthropic_tools,
                messages=[{"role": "user", "content": "Прочитай https://modelcontextprotocol.io и в двух фразах объясни, что такое MCP"}]
            )

            # Если модель решит использовать инструмент, харнесс вызовет его:
            # result = await session.call_tool(tool_name, tool_args)

            print(f"[АГЕНТ]: {response.content}")


if __name__ == "__main__":
    asyncio.run(run_mcp_agent())
