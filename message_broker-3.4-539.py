import hmac
import hashlib
import json


class SecureAgentMessageBroker:
    def __init__(self):
        # Хранилище симметричных ключей агентов для верификации HMAC подписей
        self.agent_keys = {}
        # Матрица разрешений на передачу сообщений (routing access control matrix)
        self.routing_policies = {}

    def register_agent(self, agent_name, secret_key):
        """Регистрация агента в системе и генерация его ключа безопасности."""
        self.agent_keys[agent_name] = secret_key.encode("utf-8")
        print(f"[Брокер] Агент '{agent_name}' успешно зарегистрирован с секретным ключом.")

    def set_routing_policy(self, sender, receiver, is_allowed=True):
        """Настройка правил сетевого взаимодействия между агентами."""
        if sender not in self.routing_policies:
            self.routing_policies[sender] = {}
        self.routing_policies[sender][receiver] = is_allowed
        print(f"[Брокер] Установлено правило: '{sender}' -> '{receiver}' (Разрешено: {is_allowed})")

    def _verify_signature(self, sender, payload, signature):
        # Проверка целостности и авторства сообщения по алгоритму HMAC-SHA256
        if sender not in self.agent_keys:
            return False

        # Упорядочиваем JSON-ключи для консистентного хэширования
        payload_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
        expected_signature = hmac.new(
            self.agent_keys[sender],
            payload_bytes,
            hashlib.sha256
        ).hexdigest()

        # Безопасное сравнение строк во избежание атак по времени (timing attacks)
        return hmac.compare_digest(expected_signature.encode("utf-8"), str(signature).encode("utf-8"))

    def route_message(self, sender, receiver, payload, signature):
        """Безопасный прием, верификация и маршрутизация сообщения между агентами."""
        # 1. Верификация цифровой подписи
        if not self._verify_signature(sender, payload, signature):
            print(f"[БРОКЕР ТРЕВОГА]: Зафиксирована неверная цифровая подпись от '{sender}'!")
            return "Ошибка безопасности: Сообщение отклонено брокером из-за неверной подписи."

        # 2. Проверка прав доступа в матрице маршрутизации
        allowed_destinations = self.routing_policies.get(sender, {})
        if not allowed_destinations.get(receiver, False):
            print(f"[БРОКЕР ТРЕВОГА]: Попытка несанкционированной отправки сообщения: '{sender}' -> '{receiver}'!")
            return f"Ошибка безопасности: У агента '{sender}' нет прав на отправку сообщений агенту '{receiver}'."

        print(f"[Брокер] Сообщение от '{sender}' успешно верифицировано и доставлено агенту '{receiver}'.")
        return f"Успешно доставлено агенту '{receiver}': {payload}"
