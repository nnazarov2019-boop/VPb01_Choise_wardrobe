"""
Модуль сборки и форматирования рекомендаций по одежде.

Превращает сырые данные от weather_aggregator и wardrobe_engine
в понятный пользователю список рекомендаций по дням.
"""

from __future__ import annotations

from typing import Any

from core.integrations import (
    search_marketplace_item,
    send_telegram_reminder,
)
from core.wardrobe_engine import pick_clothing, validate_wardrobe


# ─── Валидация входных данных ──────────────────────────────────────────────────


class RecommendationBuilderError(Exception):
    """Базовое исключение для ошибок модуля recommendation_builder."""


class InvalidDatesError(RecommendationBuilderError):
    """Исключение при некорректном списке дат."""


class InvalidWardrobeError(RecommendationBuilderError):
    """Исключение при некорректной структуре гардероба."""


def validate_dates(dates: list[Any]) -> list[str]:
    """
    Проверяет корректность списка дат.

    Параметры:
        dates: список дат для проверки

    Возвращает:
        список строк с датами в формате ГГГГ-ММ-ДД

    Исключения:
        InvalidDatesError: если список дат пуст, не является списком,
                           или содержит некорректные значения
    """
    errors: list[str] = []

    if not isinstance(dates, list):
        raise InvalidDatesError("Даты должны быть переданы в виде списка.")

    if len(dates) == 0:
        raise InvalidDatesError("Список дат не должен быть пустым.")

    from datetime import datetime

    validated: list[str] = []
    for idx, d in enumerate(dates):
        if not isinstance(d, str):
            errors.append(f"Дата [{idx}] должна быть строкой, получено {type(d).__name__}.")
            continue
        try:
            datetime.strptime(d, "%Y-%m-%d")
            validated.append(d)
        except ValueError:
            errors.append(
                f"Дата [{idx}] '{d}' не соответствует формату ГГГГ-ММ-ДД."
            )

    if errors:
        raise InvalidDatesError(
            "Обнаружены ошибки в списке дат:\n" + "\n".join(errors)
        )

    return validated


def validate_wardrobe_data(wardrobe: dict[str, Any]) -> None:
    """
    Проверяет корректность структуры гардероба.

    Параметры:
        wardrobe: словарь с гардеробом

    Исключения:
        InvalidWardrobeError: если структура гардероба некорректна
    """
    if not isinstance(wardrobe, dict):
        raise InvalidWardrobeError("Гардероб должен быть словарём (dict).")

    errors = validate_wardrobe(wardrobe)
    if errors:
        raise InvalidWardrobeError(
            "Обнаружены ошибки в структуре гардероба:\n" + "\n".join(errors)
        )


# ─── Формирование пояснений ────────────────────────────────────────────────────


def _build_explanation(
    item_name: str,
    category: str,
    temp: float,
    precipitation: str,
    wind_speed: float,
) -> str:
    """
    Формирует краткое текстовое пояснение, почему вещь подходит.

    Параметры:
        item_name: название вещи
        category: категория вещи
        temp: средняя температура за сутки
        precipitation: тип осадков
        wind_speed: скорость ветра

    Возвращает:
        строка с пояснением
    """
    parts: list[str] = [f"{item_name} — подходит для температуры {temp:.1f}°C"]

    if precipitation == "дождь":
        parts.append("защищает от дождя")
    elif precipitation == "снег":
        parts.append("подходит для снежной погоды")

    if wind_speed > 5.0:
        parts.append("защищает от ветра")

    return ". ".join(parts) + "."


def _build_shopping_suggestion(category: str, weather: dict[str, Any]) -> str:
    """
    Формирует предложение добавить вещь в список покупок.

    Параметры:
        category: категория, для которой нет подходящей одежды
        weather: словарь с прогнозом погоды

    Возвращает:
        строка с предложением
    """
    temp = (weather["temp_day"] + weather["temp_night"]) / 2.0
    return (
        f"Нет подходящей одежды в категории '{category}' "
        f"для температуры {temp:.1f}°C. "
        f"Рекомендуется добавить в список покупок."
    )


# ─── Основная функция сборки рекомендаций ──────────────────────────────────────


def build_recommendations(
    weather_forecasts: list[dict[str, Any]],
    wardrobe: dict[str, Any],
    dates: list[str] | None = None,
) -> list[dict[str, Any]]:
    """
    Формирует итоговые рекомендации по одежде на каждый день.

    Для каждого дня формируется:
        - date: дата
        - weather: исходный прогноз погоды
        - recommendations: список подобранных вещей с пояснениями
        - missing_categories: список категорий, для которых нет подходящей одежды
        - shopping_list: предложения по добавлению вещей в список покупок

    Параметры:
        weather_forecasts: список прогнозов погоды (результат get_weather_for_dates)
        wardrobe: словарь с гардеробом
        dates: опциональный список дат для валидации

    Возвращает:
        список словарей с рекомендациями по дням

    Исключения:
        InvalidWardrobeError: если гардероб некорректен
        InvalidDatesError: если даты некорректны
    """
    # Валидация гардероба
    validate_wardrobe_data(wardrobe)

    # Валидация дат, если переданы
    if dates is not None:
        validate_dates(dates)

    if not weather_forecasts:
        return []

    results: list[dict[str, Any]] = []

    for forecast in weather_forecasts:
        date = forecast.get("date", "неизвестная дата")
        temp_day = forecast.get("temp_day", 0.0)
        temp_night = forecast.get("temp_night", 0.0)
        avg_temp = (temp_day + temp_night) / 2.0
        precipitation = forecast.get("precipitation", "ясно")
        wind_speed = forecast.get("wind_speed", 0.0)

        # Подбор вещей через wardrobe_engine
        picked = pick_clothing(forecast, wardrobe)

        recommendations: list[dict[str, str]] = []
        missing_categories: list[str] = []
        shopping_list: list[str] = []

        for category, items in picked.items():
            if isinstance(items, list) and items:
                for item_name in items:
                    explanation = _build_explanation(
                        item_name=item_name,
                        category=category,
                        temp=avg_temp,
                        precipitation=precipitation,
                        wind_speed=wind_speed,
                    )
                    recommendations.append({
                        "category": category,
                        "item": item_name,
                        "explanation": explanation,
                    })
            else:
                missing_categories.append(category)
                suggestion = _build_shopping_suggestion(category, forecast)
                shopping_list.append(suggestion)

        day_result: dict[str, Any] = {
            "date": date,
            "weather": {
                "temp_day": temp_day,
                "temp_night": temp_night,
                "precipitation": precipitation,
                "wind_speed": wind_speed,
            },
            "recommendations": recommendations,
            "missing_categories": missing_categories,
            "shopping_list": shopping_list,
        }

        # Заглушка: поиск на маркетплейсе для отсутствующих категорий
        if shopping_list:
            for category in missing_categories:
                search_marketplace_item(query=category, category=category)

        # Заглушка: отправка напоминания в Telegram
        if recommendations:
            summary = (
                f"Рекомендации на {date}: "
                f"подобрано {len(recommendations)} вещей"
            )
            send_telegram_reminder(chat_id="default", text=summary)

        results.append(day_result)

    return results


# ─── Форматирование для вывода ─────────────────────────────────────────────────


def format_recommendations(recommendations: list[dict[str, Any]]) -> str:
    """
    Форматирует список рекомендаций в читаемый текст.

    Параметры:
        recommendations: результат функции build_recommendations

    Возвращает:
        многострочную строку с форматированным выводом
    """
    if not recommendations:
        return "Нет данных для отображения рекомендаций."

    lines: list[str] = []
    lines.append("=" * 60)
    lines.append("РЕКОМЕНДАЦИИ ПО ОДЕЖДЕ")
    lines.append("=" * 60)

    for day in recommendations:
        lines.append("")
        lines.append(f"[Дата] {day['date']}")
        lines.append("-" * 40)
        w = day["weather"]
        lines.append(
            f"[Темп] Днём: {w['temp_day']:.1f}°C  |  "
            f"Ночью: {w['temp_night']:.1f}°C  |  "
            f"Осадки: {w['precipitation']}  |  "
            f"Ветер: {w['wind_speed']} м/с"
        )
        lines.append("")

        if day["recommendations"]:
            lines.append("  [Одежда] Рекомендуемые вещи:")
            for rec in day["recommendations"]:
                lines.append(f"    * [{rec['category']}] {rec['item']}")
                lines.append(f"      {rec['explanation']}")
        else:
            lines.append("  [!!] Нет подходящих вещей ни в одной категории.")

        if day["shopping_list"]:
            lines.append("")
            lines.append("  [Купить] Список покупок:")
            for suggestion in day["shopping_list"]:
                lines.append(f"    * {suggestion}")

        lines.append("")

    lines.append("=" * 60)
    return "\n".join(lines)