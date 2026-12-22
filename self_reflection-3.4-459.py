import json
import urllib.request


class SelfReflectionSkill:
    def __init__(self, api_key):
        self.api_key = api_key

    def _call_llm(self, prompt, system_prompt, model="gpt-6.1-terra"):
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        data = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        }
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(data).encode("utf-8"),
            headers=headers
        )
        try:
            with urllib.request.urlopen(req) as response:
                res = json.loads(response.read().decode("utf-8"))
                return res["choices"][0]["message"]["content"].strip()
        except Exception as e:
            return f"Ошибка вызова LLM: {str(e)}"

    def execute(self, topic: str) -> str:
        """Навык написания качественных аналитических статей с саморефлексией. Принимает тему и возвращает выверенный материал."""
        # Шаг 1: Генерация первого чернового варианта статьи
        print(f"[Навык саморефлексии] Шаг 1: Создание черновика по теме: {topic}")
        draft_system = "Вы - профессиональный технический аналитик. Напишите подробную статью по теме."
        draft = self._call_llm(topic, draft_system)

        # Шаг 2: Критический разбор черновика (саморефлексия)
        print("[Навык саморефлексии] Шаг 2: Анализ черновика главным редактором")
        critique_system = """Вы - строгий главный редактор технического издания. Проанализируйте предоставленный черновик статьи.
Найдите логические пробелы, слабые аргументы, недостаток деталей или фактические неточности.
Напишите список конкретных замечаний для улучшения текста. Будьте критичны и прямолинейны."""
        critique = self._call_llm(draft, critique_system)
        print(f"[Навык саморефлексии] Найдено замечаний:\n{critique}\n")

        # Шаг 3: Переписывание статьи с учетом замечаний редактора
        print("[Навык саморефлексии] Шаг 3: Исправление статьи на основе критики")
        revision_system = """Вы - опытный технический писатель. Перепишите исходный черновик статьи, полностью исправив все замечания из списка критики.
Сохраните глубокий технический тон и сделайте материал максимально содержательным и структурированным."""

        revision_prompt = f"Исходный черновик статьи:\n{draft}\n\nСписок замечаний для исправления:\n{critique}"
        final_text = self._call_llm(revision_prompt, revision_system)

        print("[Навык саморефлексии] Финальный текст успешно подготовлен.")
        return final_text
