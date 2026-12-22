class SafeMemoryManager:
    def __init__(self, system_prompt, max_tokens=1500):
        self.system_prompt = system_prompt
        self.max_tokens = max_tokens
        # Системный промпт жестко закреплен на нулевой позиции
        self.messages = [{"role": "system", "content": system_prompt}]

    def estimate_tokens(self, text):
        """
        Подсчет токенов через tiktoken, если библиотека доступна — это дает
        точный результат для любого языка, включая кириллицу, где BPE-токенизаторы
        режут текст иначе, чем можно предсказать по количеству слов.
        Если tiktoken не установлен, используется грубая эвристика как запасной
        вариант (ее не стоит использовать в проде).
        """
        try:
            import tiktoken
            encoding = tiktoken.get_encoding("cl100k_base")
            return len(encoding.encode(text))
        except ImportError:
            # Запасной вариант без внешней зависимости: очень приблизительная оценка.
            # Для кириллицы эта формула занижает реальное число токенов в 1.5-2 раза,
            # поэтому в продакшене обязательно используйте tiktoken или аналог.
            return int(len(text.split()) * 1.3) + 2

    def get_total_tokens(self):
        return sum(self.estimate_tokens(m["content"]) for m in self.messages)

    def add_message(self, role, content):
        if role == "system":
            # Запрещаем изменять системный промпт через стандартное добавление сообщений
            print("Попытка перезаписи системного промпта заблокирована.")
            return

        # Оцениваем размер нового сообщения до его добавления
        new_msg_tokens = self.estimate_tokens(content)
        system_tokens = self.estimate_tokens(self.system_prompt)

        # Если само по себе новое сообщение превышает доступный лимит за вычетом системного промпта
        if new_msg_tokens > (self.max_tokens - system_tokens - 50):
            print("Предупреждение: Входящее сообщение слишком велико. Принудительное усечение.")
            allowed_tokens = self.max_tokens - system_tokens - 100
            words = content.split()
            truncated_words = words[:int(allowed_tokens / 1.3)]
            content = " ".join(truncated_words) + " [Внимание: Данные усечены из-за лимита контекста]"

        self.messages.append({"role": role, "content": content})
        # Запускаем оптимизацию контекста после добавления
        self.optimize_context()

    def optimize_context(self):
        total_tokens = self.get_total_tokens()
        if total_tokens <= self.max_tokens:
            return

        print(f"Оптимизация контекста: Текущий объем {total_tokens} токенов превышает лимит {self.max_tokens}")

        # Удаляем самые старые сообщения, но никогда не трогаем системный промпт на индексе 0
        # Индекс 1 всегда указывает на самое старое пользовательское или ассистентское сообщение
        while total_tokens > self.max_tokens and len(self.messages) > 2:
            removed = self.messages.pop(1)
            print(f"Безопасное удаление старого сообщения из истории: {removed['role']}")
            total_tokens = self.get_total_tokens()

        print(f"Оптимизация завершена. Текущий объем контекста: {total_tokens} токенов.")

    def get_messages(self):
        return self.messages
