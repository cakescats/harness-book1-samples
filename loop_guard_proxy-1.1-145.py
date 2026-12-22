import httpx
import time
import hashlib
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import StreamingResponse
from collections import deque

app = FastAPI()

# Настройки безопасности
TARGET_URL = "http://localhost:20128"
MAX_REQUESTS_PER_MINUTE = 15
MAX_DUPLICATE_CONTENT = 3  # Сколько раз подряд можно слать один и тот же промпт

# Хранилище для истории запросов: (timestamp, content_hash)
request_history = deque()


def get_content_hash(body: dict) -> str:
    """Извлекает последнее сообщение и создает его уникальный отпечаток"""
    try:
        messages = body.get("messages", [])
        if not messages:
            return ""
        last_content = messages[-1].get("content", "")
        return hashlib.md5(last_content.encode()).hexdigest()
    except Exception:
        return ""


@app.post("/v1/chat/completions")
async def proxy_chat(request: Request):
    body = await request.json()
    now = time.time()
    content_hash = get_content_hash(body)

    # 1. Защита от частоты запросов (Rate Limit)
    # Очищаем историю от старых записей (старше 60 секунд)
    while request_history and request_history[0][0] < now - 60:
        request_history.popleft()

    if len(request_history) >= MAX_REQUESTS_PER_MINUTE:
        print("[ALARM] Превышен лимит запросов! Остановка агента.")
        raise HTTPException(status_code=429, detail="Too many requests. Kill switch activated.")

    # 2. Защита от циклов (Duplicate Detection)
    # Считаем, сколько раз такой же контент встречался в последних запросах
    duplicates = [h for t, h in request_history if h == content_hash]
    if len(duplicates) >= MAX_DUPLICATE_CONTENT and content_hash != "":
        print("[ALARM] Обнаружен цикл! Агент повторяет один и тот же запрос.")
        raise HTTPException(status_code=429, detail="Cycle detected. Kill switch activated.")

    # Добавляем текущий запрос в историю
    request_history.append((now, content_hash))
    print(f"[LOG] Запрос принят. В очереди за минуту: {len(request_history)}")

    # 3. Перенаправление в OmniRoute
    async def stream_response():
        async with httpx.AsyncClient() as client:
            headers = {k: v for k, v in request.headers.items() if k.lower() not in ("host", "content-length")}
            try:
                async with client.stream(
                    "POST", f"{TARGET_URL}/v1/chat/completions",
                    json=body, headers=headers, timeout=60.0
                ) as response:
                    async for chunk in response.aiter_bytes():
                        yield chunk
            except Exception as e:
                yield f"Error: {str(e)}".encode()

    return StreamingResponse(stream_response(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
