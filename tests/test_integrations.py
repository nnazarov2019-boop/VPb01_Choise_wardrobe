"""
Тесты для модуля core/integrations.py (заглушки внешних интеграций).

Проверяет, что:
    - каждая функция-заглушка возвращает словарь с ожидаемой структурой
    - ни одна заглушка не выбрасывает исключений
    - сообщение в ответе соответствует константе STUB_MESSAGE
"""

from __future__ import annotations

from core.integrations import (
    STUB_MESSAGE,
    search_marketplace_item,
    send_max_reminder,
    send_telegram_reminder,
    send_vk_reminder,
)


# ─── Telegram ────────────────────────────────────────────────────────────────────


def test_send_telegram_reminder_returns_dict():
    """Заглушка send_telegram_reminder возвращает словарь."""
    result = send_telegram_reminder(chat_id=12345, text="test")
    assert isinstance(result, dict)


def test_send_telegram_reminder_contains_expected_keys():
    """Результат send_telegram_reminder содержит все ожидаемые ключи."""
    result = send_telegram_reminder(chat_id="user_1", text="hello")
    assert "success" in result
    assert "message" in result
    assert "integration" in result
    assert "chat_id" in result


def test_send_telegram_reminder_stub_message():
    """Заглушка send_telegram_reminder возвращает STUB_MESSAGE."""
    result = send_telegram_reminder(chat_id=1, text="test")
    assert result["message"] == STUB_MESSAGE
    assert result["success"] is False


def test_send_telegram_reminder_integration_name():
    """Поле integration содержит 'telegram'."""
    result = send_telegram_reminder(chat_id=1, text="test")
    assert result["integration"] == "telegram"


# ─── Max ─────────────────────────────────────────────────────────────────────────


def test_send_max_reminder_returns_dict():
    """Заглушка send_max_reminder возвращает словарь."""
    result = send_max_reminder(chat_id=999, text="test")
    assert isinstance(result, dict)


def test_send_max_reminder_contains_expected_keys():
    """Результат send_max_reminder содержит все ожидаемые ключи."""
    result = send_max_reminder(chat_id="chat_1", text="hello")
    assert "success" in result
    assert "message" in result
    assert "integration" in result
    assert "chat_id" in result


def test_send_max_reminder_stub_message():
    """Заглушка send_max_reminder возвращает STUB_MESSAGE."""
    result = send_max_reminder(chat_id=1, text="test")
    assert result["message"] == STUB_MESSAGE
    assert result["success"] is False


def test_send_max_reminder_integration_name():
    """Поле integration содержит 'max'."""
    result = send_max_reminder(chat_id=1, text="test")
    assert result["integration"] == "max"


# ─── VK ──────────────────────────────────────────────────────────────────────────


def test_send_vk_reminder_returns_dict():
    """Заглушка send_vk_reminder возвращает словарь."""
    result = send_vk_reminder(user_id=555, text="test")
    assert isinstance(result, dict)


def test_send_vk_reminder_contains_expected_keys():
    """Результат send_vk_reminder содержит все ожидаемые ключи."""
    result = send_vk_reminder(user_id="user_vk", text="hello")
    assert "success" in result
    assert "message" in result
    assert "integration" in result
    assert "user_id" in result


def test_send_vk_reminder_stub_message():
    """Заглушка send_vk_reminder возвращает STUB_MESSAGE."""
    result = send_vk_reminder(user_id=1, text="test")
    assert result["message"] == STUB_MESSAGE
    assert result["success"] is False


def test_send_vk_reminder_integration_name():
    """Поле integration содержит 'vk'."""
    result = send_vk_reminder(user_id=1, text="test")
    assert result["integration"] == "vk"


# ─── Marketplace ─────────────────────────────────────────────────────────────────


def test_search_marketplace_item_returns_dict():
    """Заглушка search_marketplace_item возвращает словарь."""
    result = search_marketplace_item(query="куртка")
    assert isinstance(result, dict)


def test_search_marketplace_item_contains_expected_keys():
    """Результат search_marketplace_item содержит все ожидаемые ключи."""
    result = search_marketplace_item(query="шапка", category="головные уборы")
    assert "success" in result
    assert "message" in result
    assert "integration" in result
    assert "query" in result
    assert "category" in result


def test_search_marketplace_item_stub_message():
    """Заглушка search_marketplace_item возвращает STUB_MESSAGE."""
    result = search_marketplace_item(query="test")
    assert result["message"] == STUB_MESSAGE
    assert result["success"] is False


def test_search_marketplace_item_integration_name():
    """Поле integration содержит 'marketplace'."""
    result = search_marketplace_item(query="test")
    assert result["integration"] == "marketplace"


def test_search_marketplace_item_without_category():
    """Заглушка search_marketplace_item работает без указания категории."""
    result = search_marketplace_item(query="кроссовки")
    assert result["query"] == "кроссовки"
    assert result["category"] is None


# ─── Интеграционные проверки ─────────────────────────────────────────────────────


def test_all_stubs_return_same_message():
    """Все заглушки возвращают одинаковое сообщение STUB_MESSAGE."""
    results = [
        send_telegram_reminder(chat_id=1, text="t"),
        send_max_reminder(chat_id=1, text="t"),
        send_vk_reminder(user_id=1, text="t"),
        search_marketplace_item(query="t"),
    ]
    for r in results:
        assert r["message"] == STUB_MESSAGE


def test_all_stubs_indicate_not_implemented():
    """Все заглушки возвращают success=False."""
    results = [
        send_telegram_reminder(chat_id=1, text="t"),
        send_max_reminder(chat_id=1, text="t"),
        send_vk_reminder(user_id=1, text="t"),
        search_marketplace_item(query="t"),
    ]
    for r in results:
        assert r["success"] is False


def test_stubs_accept_kwargs_without_error():
    """Заглушки принимают произвольные kwargs без ошибок."""
    send_telegram_reminder(chat_id=1, text="t", extra="val", priority="high")
    send_max_reminder(chat_id=1, text="t", retry=3)
    send_vk_reminder(user_id=1, text="t", schedule="tomorrow")
    search_marketplace_item(query="t", price_from=100, price_to=500)
    # Если дошли сюда — исключений нет
    assert True