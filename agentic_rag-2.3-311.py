# pip install chromadb "tokenizers<0.22"
import chromadb

# 1. Инициализация локальной векторной базы (в памяти для примера)
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="corporate_wiki")

# Имитация загрузки корпоративных данных (обычно это делается отдельным скриптом)
collection.add(
    documents=["Проект Альфа запускается 15 сентября.", "Бюджет проекта Альфа составляет 500 тысяч."],
    metadatas=[{"source": "doc1"}, {"source": "doc2"}],
    ids=["id1", "id2"]
)

# 2. Описание инструмента для агента (JSON Schema)
RAG_TOOL = {
    "name": "search_knowledge_base",
    "description": "Искать информацию в корпоративной базе знаний. Используй этот инструмент, если тебе нужны внутренние регламенты, бюджеты или даты.",
    "input_schema": {
        "type": "object",
        "properties": {
            "search_query": {
                "type": "string",
                "description": "Ключевые слова или семантический запрос для поиска. Формулируй кратко."
            },
            "num_results": {
                "type": "integer",
                "description": "Сколько фрагментов текста вернуть (от 1 до 5)."
            }
        },
        "required": ["search_query", "num_results"]
    }
}


# 3. Физическая функция, которую вызывает харнесс
def search_knowledge_base(search_query: str, num_results: int = 2) -> str:
    """Выполняет векторный поиск и возвращает склеенный контекст."""
    print(f"\n   [БАЗА ЗНАНИЙ]: Поиск по запросу -> '{search_query}'")

    try:
        # Векторный запрос к ChromaDB
        results = collection.query(
            query_texts=[search_query],
            n_results=num_results
        )

        # Извлекаем найденные документы
        documents = results.get("documents", [[]])[0]

        if not documents:
            return "Поиск не дал результатов. Попробуйте перефразировать запрос."

        # Склеиваем результаты в единый текст для возврата агенту
        formatted_result = "НАЙДЕННЫЕ ФРАГМЕНТЫ:\n"
        for i, doc in enumerate(documents):
            formatted_result += f"{i+1}. {doc}\n"

        return formatted_result

    except Exception as e:
        return f"SYSTEM_ERROR: Ошибка доступа к базе данных: {str(e)}"
