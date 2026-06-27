"""
Flask-интерфейс для получения рекомендаций по одежде через веб-форму.

Маршруты:
    GET  /                — HTML-форма с календарём и загрузкой гардероба
    POST /upload-wardrobe — загрузка JSON-файла гардероба на сервер
    POST /recommend-form  — получение рекомендаций (форма -> отформатированный текст)

Запуск:
    python app.py
    или
    flask run
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

from core.integrations import (
    search_marketplace_item,
    send_telegram_reminder,
)
from core.recommendation_builder import (
    InvalidDatesError,
    InvalidWardrobeError,
    build_recommendations,
    format_recommendations,
)
from core.weather_aggregator import get_weather_for_dates

app = Flask(__name__)

# Максимальный размер загружаемого файла — 1 MB
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024


# ─── Вспомогательные функции ──────────────────────────────────────────────────


def _load_json_from_request() -> dict[str, Any] | None:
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


# ─── Маршруты ─────────────────────────────────────────────────────────────────


@app.route("/", methods=["GET"])
def index():
    """Главная страница с HTML-формой, календарём и загрузкой гардероба."""
    return render_template("index.html")


@app.route("/upload-wardrobe", methods=["POST"])
def upload_wardrobe():
    """
    Загружает JSON-файл гардероба на сервер.

    Ожидает multipart/form-data с полем 'file' — JSON-файл гардероба.

    Возвращает:
        JSON с ключами:
            - success: true/false
            - filename: имя загруженного файла (при успехе)
            - wardrobe: содержимое гардероба (при успехе)
            - error: сообщение об ошибке (при неудаче)
    """
    # Проверка, что файл передан
    if "file" not in request.files:
        return jsonify({
            "success": False,
            "error": "Файл не передан. Используйте поле 'file' в multipart/form-data.",
        }), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({
            "success": False,
            "error": "Имя файла не может быть пустым.",
        }), 400

    # Проверка расширения
    if not file.filename.lower().endswith(".json"):
        return jsonify({
            "success": False,
            "error": "Допустимы только файлы с расширением .json.",
        }), 400

    # Чтение и парсинг JSON
    try:
        content = file.read().decode("utf-8")
        wardrobe_data = json.loads(content)
    except json.JSONDecodeError as e:
        return jsonify({
            "success": False,
            "error": f"Некорректный JSON в файле: {e}",
        }), 400
    except UnicodeDecodeError:
        return jsonify({
            "success": False,
            "error": "Файл должен быть в кодировке UTF-8.",
        }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Ошибка при чтении файла: {e}",
        }), 400

    # Валидация структуры гардероба через ядро
    try:
        from core.recommendation_builder import validate_wardrobe_data

        validate_wardrobe_data(wardrobe_data)
    except InvalidWardrobeError as e:
        return jsonify({
            "success": False,
            "error": f"Некорректная структура гардероба: {e}",
        }), 400

    return jsonify({
        "success": True,
        "filename": file.filename,
        "wardrobe": wardrobe_data,
    }), 200


@app.route("/recommend-form", methods=["POST"])
def recommend_form():
    """
    Принимает данные из формы, возвращает отформатированные рекомендации.

    Ожидает JSON с полями:
        - dates: список строк с датами в формате ГГГГ-ММ-ДД
        - wardrobe: объект гардероба

    Возвращает:
        JSON с ключами:
            - success: true/false
            - formatted: отформатированный текст рекомендаций (при успехе)
            - error: сообщение об ошибке (при неудаче)
    """
    # 1. Проверка, что тело — валидный JSON
    payload = _load_json_from_request()
    if payload is None:
        return jsonify({
            "success": False,
            "error": "Некорректный JSON в теле запроса. "
                     "Убедитесь, что Content-Type: application/json.",
        }), 400

    # 2. Проверка наличия обязательных полей
    if "dates" not in payload:
        return jsonify({
            "success": False,
            "error": "Отсутствует обязательное поле 'dates'.",
        }), 400

    if "wardrobe" not in payload:
        return jsonify({
            "success": False,
            "error": "Отсутствует обязательное поле 'wardrobe'. "
                     "Сначала загрузите гардероб.",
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

    # 5. Форматирование результата через ядро
    formatted = format_recommendations(recommendations)

    # Заглушки внешних интеграций
    search_marketplace_item(query="кроссовки", category="обувь")
    send_telegram_reminder(
        chat_id="default",
        text="Рекомендации по одежде готовы. Проверьте в приложении.",
    )

    return jsonify({
        "success": True,
        "formatted": formatted,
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