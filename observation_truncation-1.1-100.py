def truncate_observation(text: str, max_chars: int = 2000) -> str:
    """
    Не самая умная обрезка слишком длинных ответов от среды.
    Сохраняет начало и конец текста, вырезая середину.
    """
    if len(text) <= max_chars:
        return text

    half = max_chars // 2  # Оставляем верхнюю половину и нижнюю половину
    top_part = text[:half]
    bottom_part = text[-half:]

    warning = f"\n\n... [СИСТЕМНОЕ СООБЩЕНИЕ: Текст превысил лимит. Вырезано {len(text) - max_chars} символов] ...\n\n"

    return top_part + warning + bottom_part
