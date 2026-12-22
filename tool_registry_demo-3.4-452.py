registry = ToolRegistry()


@registry.register
def read_local_file(filename: str) -> str:
    """Прочитать содержимое текстового файла с диска. Передавайте только имя файла."""
    import os
    # Ограничиваем пути для безопасности
    safe_name = os.path.basename(filename)
    try:
        with open(safe_name, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        # Информативный ответ вместо падения всей системы
        return f"Ошибка: Файл {safe_name} не найден. Проверьте имя файла."
    except Exception as e:
        return f"Ошибка доступа к файлу: {str(e)}"


@registry.register
def search_knowledge_base(query: str) -> str:
    """Найти справочную информацию во внутренней базе знаний компании по ключевым словам."""
    db = {
        "график": "Офис работает с 9:00 до 18:00, суббота и воскресенье - выходные.",
        "отпуск": "Для оформления отпуска необходимо написать заявление за две недели."
    }
    query_lower = query.lower()
    results = []
    for key, val in db.items():
        if key in query_lower:
            results.append(val)
    if results:
        return " ".join(results)
    return f"По запросу '{query}' ничего не найдено в базе знаний. Попробуйте изменить ключевые слова."
