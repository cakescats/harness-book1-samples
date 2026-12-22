import json
import math
import urllib.request


def calculate_cosine_similarity(vector_a, vector_b):
    if not vector_a or not vector_b:
        return 0.0
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))
    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))
    if magnitude_a == 0.0 or magnitude_b == 0.0:
        return 0.0
    return dot_product / (magnitude_a * magnitude_b)


class SemanticSearchSkill:
    def __init__(self, api_key, embedding_model="text-embedding-3-small", chat_model="gpt-6.1-terra"):
        self.api_key = api_key
        self.embedding_model = embedding_model
        self.chat_model = chat_model
        self.documents = []
        self.embeddings = []

    def _get_embedding(self, text):
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        data = {
            "input": text,
            "model": self.embedding_model
        }
        req = urllib.request.Request(
            "https://api.openai.com/v1/embeddings",
            data=json.dumps(data).encode("utf-8"),
            headers=headers
        )
        try:
            with urllib.request.urlopen(req) as response:
                res = json.loads(response.read().decode("utf-8"))
                return res["data"][0]["embedding"]
        except Exception as e:
            print(f"Ошибка получения эмбеддинга: {str(e)}")
            return []

    def _call_chat_api(self, system_prompt, user_prompt):
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        data = {
            "model": self.chat_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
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
            return f"Ошибка генерации ответа: {str(e)}"

    def add_document_to_knowledge_base(self, text):
        print(f"[Навык RAG] Индексация нового документа: {text[:50]}...")
        embedding = self._get_embedding(text)
        if embedding:
            self.documents.append(text)
            self.embeddings.append(embedding)
            print("[Навык RAG] Документ успешно добавлен в индекс.")
        else:
            print("[Навык RAG] Не удалось проиндексировать документ.")

    def execute_semantic_search(self, user_query, top_k=1):
        """Навык поиска ответов на вопросы по закрытой базе знаний компании. Находит релевантный документ и формулирует ответ."""
        print(f"[Навык RAG] Получен поисковый запрос: {user_query}")
        query_embedding = self._get_embedding(user_query)
        if not query_embedding or not self.embeddings:
            return "База знаний пуста или не удалось обработать поисковый запрос."

        scored_documents = []
        for doc, doc_emb in zip(self.documents, self.embeddings):
            similarity = calculate_cosine_similarity(query_embedding, doc_emb)
            scored_documents.append((similarity, doc))

        # Сортируем документы по убыванию косинусного сходства
        scored_documents.sort(key=lambda x: x[0], reverse=True)
        relevant_docs = scored_documents[:top_k]

        if not relevant_docs or relevant_docs[0][0] < 0.3:
            return "К сожалению, в базе знаний не найдено достаточно точной информации для ответа на этот вопрос."

        context = "\n---\n".join(doc for score, doc in relevant_docs)
        print(f"[Навык RAG] Найден наиболее релевантный фрагмент с оценкой схожести: {relevant_docs[0][0]:.4f}")

        system_prompt = "Вы - квалифицированный корпоративный ассистент. Ответьте на вопрос пользователя, опираясь исключительно на предоставленный контекст. Если в контексте нет ответа, вежливо сообщите об этом."
        user_prompt = f"Контекст из базы знаний:\n{context}\n\nВопрос пользователя: {user_query}"
        return self._call_chat_api(system_prompt, user_prompt)
