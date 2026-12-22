import json
import urllib.request


class SummarizationContextManager:
    def __init__(self, api_key, max_buffer_messages=8, keep_recent_messages=3, model="gpt-6.1-terra"):
        self.api_key = api_key
        # Мягкий лимит сообщений, при превышении которого запускается сжатие
        self.max_buffer_messages = max_buffer_messages
        # Количество последних реплик, которые мы всегда оставляем без изменений
        self.keep_recent_messages = keep_recent_messages
        self.model = model
        self.system_prompt = "Вы - полезный ИИ-ассистент."
        self.summary = ""
        self.history = []  # Хранит только активные, несжатые сообщения в текущей сессии

    def _call_llm(self, messages):
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        data = {
            "model": self.model,
            "messages": messages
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
            return f"Ошибка при вызове модели для суммаризации: {str(e)}"

    def add_message(self, role, content):
        """Добавление сообщения в историю с автоматической проверкой переполнения."""
        self.history.append({"role": role, "content": content})
        # Если активная история превысила лимит, запускаем сжатие старой части
        if len(self.history) > self.max_buffer_messages:
            self.compress_history()

    def compress_history(self):
        print(f"[Память] Превышен лимит сообщений ({len(self.history)}). Запуск семантического сжатия.")

        # Разделяем историю на ту часть, которую мы сожмем, и свежие сообщения, которые останутся нетронутыми
        split_index = len(self.history) - self.keep_recent_messages
        messages_to_compress = self.history[:split_index]
        self.history = self.history[split_index:]

        # Формируем промпт для модели-суммаризатора, передавая ей старое резюме и новые сообщения
        compression_prompt = "Проанализируй следующую историю диалога ИИ-ассистента и пользователя.\n"
        if self.summary:
            compression_prompt += f"Предыдущее резюме истории: {self.summary}\n"

        compression_prompt += "Новые сообщения для добавления в резюме:\n"
        for msg in messages_to_compress:
            compression_prompt += f"{msg['role'].upper()}: {msg['content']}\n"

        compression_prompt += (
            "\nСформируй обновленное, предельно краткое резюме всей истории диалога. "
            "Выдели ключевые факты, имена, цели пользователя и принятые решения. Избегай лишних слов."
        )

        # Вызываем модель для выполнения суммаризации
        summary_messages = [
            {"role": "system", "content": "Вы - модуль сжатия памяти ИИ-агентов. Ваша задача - выделять только важные факты."},
            {"role": "user", "content": compression_prompt}
        ]

        new_summary = self._call_llm(summary_messages)
        if new_summary.startswith("Ошибка"):
            self.history = messages_to_compress + self.history
            return
        print(f"[Память] Старая часть истории успешно сжата. Новое резюме:\n{new_summary}")
        self.summary = new_summary

    def get_messages(self):
        """Сборка итогового контекста по гибридному паттерну: Системный промпт + Резюме + Активный хвост."""
        messages = [{"role": "system", "content": self.system_prompt}]

        # Если резюме уже сформировано, подставляем его в качестве служебного контекста
        if self.summary:
            messages.append({
                "role": "system",
                "content": f"Краткое содержание предыдущего обсуждения и известные факты:\n{self.summary}"
            })

        # Добавляем оставшуюся активную (несжатую) часть истории диалога
        messages.extend(self.history)
        return messages
