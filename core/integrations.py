"""
Модуль заглушек для внешних интеграций (мессенджеры и маркетплейсы).

Содержит функции-заглушки, которые имитируют отправку напоминаний
в мессенджеры и поиск товаров на маркетплейсах.

Реальная реализация будет добавлена позже (см. TODO-комментарии).
"""

from __future__ import annotations

from typing import Any

STUB_MESSAGE = "Учебная версия: функция не реализована"


def send_telegram_reminder(
    chat_id: str | int, text: str, **kwargs: Any
) -> dict[str, Any]:
    """
    Заглушка отправки напоминания в Telegram.

    Параметры:
        chat_id: идентификатор чата
        text: текст сообщения
        **kwargs: дополнительные параметры (не используются)

    Возвращает:
        словарь-заглушку с информацией о результате

    TODO: реализовать реальный вызов Telegram Bot API
    """
    # TODO: реализовать реальный вызов Telegram Bot API
    print(STUB_MESSAGE)
    return {
        "success": False,
        "message": STUB_MESSAGE,
        "integration": "telegram",
        "chat_id": str(chat_id),
    }


def send_max_reminder(
    chat_id: str | int, text: str, **kwargs: Any
) -> dict[str, Any]:
    """
    Заглушка отправки напоминания в Max (казахстанский мессенджер).

    Параметры:
        chat_id: идентификатор чата
        text: текст сообщения
        **kwargs: дополнительные параметры (не используются)

    Возвращает:
        словарь-заглушку с информацией о результате

    TODO: реализовать реальный вызов API Max
    """
    # TODO: реализовать реальный вызов API Max
    print(STUB_MESSAGE)
    return {
        "success": False,
        "message": STUB_MESSAGE,
        "integration": "max",
        "chat_id": str(chat_id),
    }


def send_vk_reminder(
    user_id: str | int, text: str, **kwargs: Any
) -> dict[str, Any]:
    """
    Заглушка отправки напоминания во ВКонтакте.

    Параметры:
        user_id: идентификатор пользователя
        text: текст сообщения
        **kwargs: дополнительные параметры (не используются)

    Возвращает:
        словарь-заглушку с информацией о результате

    TODO: реализовать реальный вызов VK API
    """
    # TODO: реализовать реальный вызов VK API
    print(STUB_MESSAGE)
    return {
        "success": False,
        "message": STUB_MESSAGE,
        "integration": "vk",
        "user_id": str(user_id),
    }


def search_marketplace_item(
    query: str, category: str | None = None, **kwargs: Any
) -> dict[str, Any]:
    """
    Заглушка поиска товара на маркетплейсе.

    Параметры:
        query: поисковый запрос (название вещи)
        category: категория товара (опционально)
        **kwargs: дополнительные параметры (не используются)

    Возвращает:
        словарь-заглушку с информацией о результате

    TODO: реализовать реальный вызов API маркетплейса
    """
    # TODO: реализовать реальный вызов API маркетплейса
    print(STUB_MESSAGE)
    return {
        "success": False,
        "message": STUB_MESSAGE,
        "integration": "marketplace",
        "query": query,
        "category": category,
    }