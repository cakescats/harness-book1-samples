import re


class SecurityAlertException(Exception):
    pass


class SafeEcosystemOrchestrator:
    def __init__(self):
        self.capability_registry = {}
        self.audit_log = []

    def register_capability(self, name, func, is_critical=False, description=""):
        """Регистрация инструмента или навыка в едином реестре экосистемы."""
        self.capability_registry[name] = {
            "func": func,
            "is_critical": is_critical,
            "description": description,
        }
        print(f"[Экосистема] Зарегистрирована возможность: {name} (Критическая: {is_critical})")

    def _audit_and_detect_anomalies(self, name, arguments):
        # Записываем вызов в журнал аудита
        self.audit_log.append({"name": name, "arguments": arguments})

        # Защита от зацикливания: один и тот же вызов три раза подряд
        recent = self.audit_log[-5:]
        same = [c for c in recent if c["name"] == name and c["arguments"] == arguments]
        if len(same) >= 3:
            raise SecurityAlertException(
                f"Обнаружена аномалия зацикливания: многократный вызов '{name}' с параметрами {arguments}."
            )

        # Ограничение длины аргументов — от инъекции гигантских промптов
        if len(str(arguments)) > 1000:
            raise SecurityAlertException(
                f"Попытка выполнения заблокирована: слишком длинный аргумент для '{name}'."
            )

    def execute_capability(self, name, arguments):
        """Безопасный запуск возможности с предварительным аудитом."""
        if name not in self.capability_registry:
            return f"Ошибка: возможность '{name}' отсутствует в реестре экосистемы."
        try:
            self._audit_and_detect_anomalies(name, arguments)
            return str(self.capability_registry[name]["func"](**arguments))
        except SecurityAlertException as sae:
            print(f"\n[КРИТИЧЕСКИЙ ИНЦИДЕНТ БЕЗОПАСНОСТИ]: {sae}")
            return f"Действие заблокировано внутренним монитором безопасности: {sae}"
        except Exception as e:
            return f"Системная ошибка при выполнении '{name}': {e}"


# Демонстрация работы безопасного оркестратора
orchestrator = SafeEcosystemOrchestrator()


# Проверять аргументы должен сам инструмент, а не общий список запрещенных
# слов в оркестраторе: список способов навредить открыт, а список того, что
# инструменту разрешено принимать, — нет. Поэтому здесь белые списки.

def simple_calculator(expression):
    # Только цифры и знаки арифметики: без букв из выражения нельзя
    # обратиться ни к одному объекту Python. Возведение в степень исключаем
    # отдельно — выражение вида 9**9**9 считается практически бесконечно.
    if "**" in expression or not re.fullmatch(r"[\d\s+\-*/().]+", expression):
        return "Ошибка: допустимы только числа и знаки + - * / ( )"
    return f"Результат вычисления: {eval(expression)}"


# Агенту доступен не «терминал», а конечный список готовых команд.
ALLOWED_COMMANDS = {
    "disk_usage": "df -h",
    "list_containers": "docker ps",
    "service_status": "systemctl status nginx",
}


def run_terminal_command(command):
    if command not in ALLOWED_COMMANDS:
        return f"Ошибка: разрешены только команды {sorted(ALLOWED_COMMANDS)}"
    return f"Команда '{ALLOWED_COMMANDS[command]}' успешно отправлена на выполнение."


orchestrator.register_capability("calculator", simple_calculator, is_critical=False)
orchestrator.register_capability("terminal", run_terminal_command, is_critical=True)
