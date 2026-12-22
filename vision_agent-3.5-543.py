import json
import base64
import urllib.request


def encode_image_to_base64(image_path):
    # Преобразование локального графического файла в строку Base64 для передачи через API
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    except Exception as e:
        print(f"Ошибка при чтении изображения: {str(e)}")
        return ""


def execute_visual_navigation_step(image_path, user_goal, api_key):
    # Метод анализа скриншота экрана для совершения навигационного действия
    base64_image = encode_image_to_base64(image_path)
    if not base64_image:
        return "Не удалось подготовить изображение для анализа."

    # Описываем роль визуального навигатора
    system_prompt = """Вы - визуальный агент управления интерфейсом операционной системы.
Проанализируйте предоставленный скриншот экрана и определите, какое действие необходимо
совершить для достижения цели пользователя.

Вам доступны следующие действия:
- click: Клик по элементу. Требует передачи координат x и y.
- type: Ввод текста в поле. Требует передачи координат x, y и самого текста.
- scroll: Прокрутка страницы. Требует передачи направления (up/down).

Координатная сетка экрана имеет размерность от 0 до 1000 по обеим осям, где (0,0) - левый
верхний угол, а (1000, 1000) - правый нижний. Определите точное местоположение целевого
элемента и верните ответ строго в формате JSON:
{
    "action": "click" или "type" или "scroll",
    "x": целое число от 0 до 1000 или null,
    "y": целое число от 0 до 1000 или null,
    "text_to_type": "текст для ввода" или null,
    "thought": "Ваше логическое обоснование выбора координат"
}
Не выводите никакого другого текста, кроме JSON-объекта."""

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    # Структура мультимодального запроса к API
    payload = {
        "model": "gpt-6.2-sol",
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Цель пользователя: {user_goal}"},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "response_format": {"type": "json_object"}
    }

    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers
    )
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            return json.loads(res["choices"][0]["message"]["content"])
    except Exception as e:
        return {"error": f"Ошибка запроса к API: {str(e)}"}
