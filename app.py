"""
Flask-интерфейс для получения рекомендаций по одежде через HTTP-запросы.

Маршруты:
    GET  /          — HTML-форма для тестирования
    POST /recommend — получение рекомендаций (JSON -> JSON)

Запуск:
    python app.py
    или
    flask run
"""

from __future__ import annotations

import json
import sys
from typing import Any

from flask import Flask, jsonify, render_template, request

from core.recommendation_builder import (
    InvalidDatesError,
    InvalidWardrobeError,
    build_recommendations,
    format_recommendations,
)
from core.weather_aggregator import get_weather_for_dates

app = Flask(__name__)


# ─── Вспомогательные функции ──────────────────────────────────────────────────


def _load_json_payload() -> dict[str, Any] | None:
    """
    Извлекает и парсит JSON из тела запроса.

    Возвращает:
        словарь с данными или None, если тело не является валидным JSON.
    """
    if not request.is_json:
        return None

    try:
        return request.get_json(force=True, silent=False)
    except Exception:
        return None


def _validate_request_payload(payload: dict[str, Any]) -> list[str]:
    """
    Проверяет наличие обязательных полей в запросе.

    Параметры:
        payload: словарь, полученный из JSON-тела запроса

    Возвращает:
        список ошибок (пустой, если все поля присутствуют)
    """
    errors: list[str] = []

    if "dates" not in payload:
        errors.append("Отсутствует обязательное поле 'dates'.")
    if "wardrobe" not in payload:
        errors.append("Отсутствует обязательное поле 'wardrobe'.")

    return errors


# ─── Маршруты ─────────────────────────────────────────────────────────────────


@app.route("/", methods=["GET"])
def index():
    """Главная страница с HTML-формой для тестирования."""
    return render_template("index.html")


@app.route("/recommend", methods=["POST"])
def recommend():
    """
    Принимает JSON с полями dates и wardrobe, возвращает JSON с рекомендациями.

    Ожидаемый JSON-запрос:
        {
            "dates": ["2026-06-01", "2026-06-15"],
            "wardrobe": { "categories": { ... } }
        }

    Возвращает:
        JSON с ключами:
            - success: true/false
            - data: список рекомендаций (при успехе)
            - error: сообщение об ошибке (при неудаче)
    """
    # 1. Проверка, что тело — валидный JSON
    payload = _load_json_payload()
    if payload is None:
        return jsonify({
            "success": False,
            "error": "Некорректный JSON в теле запроса. "
                     "Убедитесь, что Content-Type: application/json.",
        }), 400

    # 2. Проверка наличия обязательных полей
    validation_errors = _validate_request_payload(payload)
    if validation_errors:
        return jsonify({
            "success": False,
            "error": "; ".join(validation_errors),
        }), 400

    dates: list[str] = payload["dates"]
    wardrobe: dict[str, Any] = payload["wardrobe"]

    # 3. Получение погоды через ядро
    # TODO: реализовать реальный вызов внешнего API погоды
    try:
        weather_forecasts = get_weather_for_dates(dates)
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Ошибка при получении прогноза погоды: {exc}",
        }), 500

    # 4. Построение рекомендаций через ядро
    try:
        recommendations = build_recommendations(
            weather_forecasts=weather_forecasts,
            wardrobe=wardrobe,
            dates=dates,
        )
    except InvalidDatesError as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
        }), 400
    except InvalidWardrobeError as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
        }), 400
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Внутренняя ошибка сервера: {exc}",
        }), 500

    # 5. Успешный ответ
    return jsonify({
        "success": True,
        "data": recommendations,
    }), 200


# ─── Точка входа ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("Сервер рекомендаций по одежде")
    print("=" * 60)
    print(f"Запуск на http://127.0.0.1:5000")
    print("Откройте в браузере http://127.0.0.1:5000")
    print("Для остановки нажмите Ctrl+C")
    print("=" * 60)
    app.run(debug=True, host="127.0.0.1", port=5000)