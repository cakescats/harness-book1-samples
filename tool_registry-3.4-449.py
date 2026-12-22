import inspect
from typing import get_type_hints


class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, func):
        # Получаем имя функции и ее описание из Docstring
        name = func.__name__
        doc = func.__doc__ or "Описание функции отсутствует."

        # Анализируем сигнатуру функции и аннотации типов
        sig = inspect.signature(func)
        type_hints = get_type_hints(func)

        properties = {}
        required = []

        for param_name, param in sig.parameters.items():
            param_type = type_hints.get(param_name, str)

            # Сопоставляем типы Python с типами JSON Schema
            json_type = "string"
            if param_type == int:
                json_type = "integer"
            elif param_type == float:
                json_type = "number"
            elif param_type == bool:
                json_type = "boolean"
            elif param_type == list:
                json_type = "array"
            elif param_type == dict:
                json_type = "object"

            properties[param_name] = {
                "type": json_type,
                "description": f"Параметр {param_name}"
            }

            # Если параметр не имеет значения по умолчанию, он обязателен
            if param.default == inspect.Parameter.empty:
                required.append(param_name)

        # Формируем итоговую схему в формате Tool Specification для API
        schema = {
            "type": "function",
            "function": {
                "name": name,
                "description": doc.strip(),
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }

        self.tools[name] = {
            "func": func,
            "schema": schema
        }
        return func

    def get_schemas(self):
        # Возвращает массив схем всех зарегистрированных инструментов
        return [info["schema"] for info in self.tools.values()]

    def execute(self, name, arguments):
        # Безопасное выполнение инструмента с перехватом ошибок
        if name not in self.tools:
            return f"Ошибка: Инструмент {name} не зарегистрирован в системе."

        func = self.tools[name]["func"]
        try:
            # Выполняем функцию с распаковкой аргументов
            result = func(**arguments)
            return str(result)
        except Exception as e:
            # Возвращаем ошибку в текстовом виде для интерпретации моделью
            return f"Ошибка при выполнении инструмента {name}: {str(e)}"
