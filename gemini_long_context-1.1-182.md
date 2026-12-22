pip install google-genai

import os
from google import genai
from google.genai import types

# Инициализируем клиента Gemini
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


def read_entire_project(directory: str) -> str:
    """Грубый парсинг всего проекта в одну строку"""
    project_content = ""
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(('.py', '.json', '.yaml', '.md')):
                path = os.path.join(root, file)
                with open(path, 'r', encoding='utf-8') as f:
                    project_content += f"\n--- FILE: {path} ---\n{f.read()}"
    return project_content


# 1. Собираем весь код (даже если это 500 000 токенов)
codebase = read_entire_project("./my_legacy_project")

# 2. Лог ошибки с продакшена
error_log = """
[ERROR] 2026-10-12 14:32:01 - KeyError: 'user_tenant_id'
Traceback (most recent call last):
  File "/app/auth/middleware.py", line 42, in process_request
...
"""

# 3. Отправляем гигантский промпт в модель Gemini
prompt = f"""
Ты старший системный архитектор.

Ниже приведен полный исходный код всего нашего проекта и лог ошибки с продакшена.
Найди первопричину этой ошибки. Укажи точный файл, номер строки и напиши патч для исправления.

ИСХОДНЫЙ КОД:
{codebase}

ОШИБКА:
{error_log}
"""

print("Отправка данных в Gemini (анализ миллиона токенов)...")

response = client.models.generate_content(
    model='gemini-2.5-pro',  # подойдет любая актуальная Pro-модель с окном в миллион токенов
    contents=prompt,
    config=types.GenerateContentConfig(
        temperature=0.1  # Низкая температура для аналитики
    )
)

print("\n[РЕЗУЛЬТАТ АНАЛИЗА GEMINI]:\n")
print(response.text)
