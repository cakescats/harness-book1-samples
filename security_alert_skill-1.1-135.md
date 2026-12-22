---
name: send_security_alert
description: Отправляет алерт об уязвимости в чат Telegram.
  Вызывать, когда критичность находки определена как CRITICAL.
---

Аргументы: severity — критичность, repository — имя репозитория,
summary — краткое описание находки.
Токен бота и идентификатор чата берутся из переменных окружения
TG_BOT_TOKEN и TG_SECURITY_CHAT_ID и в контекст модели не попадают.

```python
import os
import requests


def run(severity: str, repository: str, summary: str) -> str:
    bot_token = os.getenv("TG_BOT_TOKEN")
    chat_id = os.getenv("TG_SECURITY_CHAT_ID")

    if not bot_token or not chat_id:
        return "Ошибка: Переменные окружения TG_BOT_TOKEN или TG_SECURITY_CHAT_ID не заданы."

    message = (
        f"🚨 *SECURITY ALERT [{severity}]*\n\n"
        f"*Репозиторий:* `{repository}`\n"
        f"*Детали:* {summary}"
    )

    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        response = requests.post(url, json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"})
        response.raise_for_status()
        return "Уведомление успешно отправлено в Telegram."
    except Exception as e:
        # Не возвращаем сырой traceback, оформляем понятную ошибку для LLM
        return f"Не удалось отправить алерт через Telegram API. Ошибка: {str(e)}"
```
