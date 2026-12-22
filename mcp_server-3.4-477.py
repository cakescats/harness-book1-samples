from mcp.server.mcpserver import MCPServer

# Создаем наш сервер

mcp = MCPServer("My Company Server")


# Превращаем обычную функцию в инструмент для нейросети
@mcp.tool()
def get_server_status(server_name: str) -> str:
    """Проверяет статус работы серверов"""
    if server_name == "main":
        return "Основной сервер работает нормально. Загрузка 20%."
    return "Сервер с таким именем не найден или выключен."


# Запускаем сервер
mcp.run()
