import json
import os


class PersistentContextManager:
    def __init__(self, session_id, db_file="agent_context_db.json"):
        self.session_id = session_id
        self.db_file = db_file
        # Начальное пустое состояние сессии
        self.state = {
            "session_id": session_id,
            "system_prompt": "Вы - финансовый ассистент. Отвечайте на вопросы профессионально.",
            "variables": {},
            "history": []
        }
        # Загружаем сохраненное состояние, если оно существует
        self._load_state_from_db()

    def _load_state_from_db(self):
        # Чтение состояния сессии из файла (имитация запроса к СУБД)
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if self.session_id in data:
                        self.state = data[self.session_id]
                        print(f"[Контекст] Состояние сессии {self.session_id} успешно восстановлено.")
            except Exception as e:
                print(f"[Контекст Ошибка] Не удалось загрузить состояние: {str(e)}")

    def save_state_to_db(self):
        # Запись текущего состояния сессии в файл (имитация записи в СУБД)
        data = {}
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                pass

        # Обновляем данные текущей сессии в общей базе
        data[self.session_id] = self.state

        try:
            with open(self.db_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"[Контекст Ошибка] Не удалось сохранить состояние: {str(e)}")

    def add_message(self, role, content):
        """Добавление нового сообщения в историю сессии с мгновенным сохранением в базу."""
        self.state["history"].append({"role": role, "content": content})
        self.save_state_to_db()

    def set_agent_variable(self, key, value):
        """Сохранение внутренней переменной состояния агента."""
        self.state["variables"][key] = value
        self.save_state_to_db()

    def get_agent_variable(self, key, default_value=None):
        """Получение внутренней переменной состояния агента."""
        return self.state["variables"].get(key, default_value)

    def get_optimized_messages(self, max_history_turns=10):
        """Формирование массива сообщений, оптимизированного под Prompt Caching.

        Статический системный промпт всегда жестко закреплен на первом месте индекса.
        Динамическая история усекается с начала, поэтому после сдвига окна
        из кэша берется только системный промпт.
        """
        # Системный промпт - это статический префикс, который кэшируется инференс-движком
        messages = [{"role": "system", "content": self.state["system_prompt"]}]

        history = self.state["history"]
        if len(history) > max_history_turns:
            # Усекаем историю, оставляя только последние N сообщений
            print(f"[Контекст] Внимание: История превысила лимит. Усечение до последних {max_history_turns} сообщений.")
            truncated_history = history[-max_history_turns:]
            messages.extend(truncated_history)
        else:
            messages.extend(history)

        return messages
