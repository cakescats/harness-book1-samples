curl https://api.deepseek.com/chat/completions \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-flash",
    "thinking": {"type": "disabled"},
    "max_tokens": 800,
    "messages": [
      {
        "role": "user",
        "content": [
          {"type": "text", "text": "Извлеки из документа магазин, дату, список товаров с ценами, налог и итоговую сумму. Проверь, что сумма позиций совпадает с итогом, и если нет — укажи это отдельным полем mismatch. Верни строго JSON без пояснений и без рассуждений в тексте ответа."},
          {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,<...>"}}
        ]
      }
    ]
  }'
