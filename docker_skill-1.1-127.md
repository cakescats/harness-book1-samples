---
name: inspect_docker_containers
description: Состояние Docker-контейнеров на сервере. Вызывать,
  когда нужно проверить, какие запущены, а какие упали.
---

Аргумент filter_status принимает значения all, running или exited.
Навык возвращает список контейнеров с именем, образом и статусом.
При недоступности Docker Daemon возвращается текст ошибки.

```python
import subprocess
import json


def run(filter_status: str = "all") -> str:
    cmd = ["docker", "ps", "-a", "--format", "{{json .}}"]
    if filter_status == "exited":
        cmd.extend(["--filter", "status=exited"])
    elif filter_status == "running":
        cmd.extend(["--filter", "status=running"])

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=10)
        lines = result.stdout.strip().split("\n")
        if not lines or lines == ['']:
            return "Контейнеры с заданным фильтром не найдены."

        containers = [json.loads(line) for line in lines]
        formatted_output = []
        for c in containers:
            formatted_output.append(f"{c.get('Names')} ({c.get('Image')}): Status {c.get('Status')}")

        return "\n".join(formatted_output)

    except subprocess.TimeoutExpired:
        return "Ошибка: Превышено время ожидания ответа от Docker Daemon (Timeout 10s)."
    except Exception as e:
        # Важно: Перехватываем исключения и отдаем понятный текст
        return f"Не удалось получить данные от Docker API: {str(e)}"
```
