"""
Модуль подбора одежды по погоде.

Содержит функции валидации гардероба и подбора вещей
на основе прогноза погоды.
"""

from typing import Any


# ─── Валидация гардероба ─────────────────────────────────────────────────────


def validate_wardrobe(wardrobe: dict[str, Any]) -> list[str]:
    """
    Проверяет корректность JSON-структуры гардероба.

    Ожидаемая структура:
        {
            "categories": {
                "<category_name>": [
                    {
                        "name": str,
                        "temperature_range": {"min": float, "max": float},
                        "material": str
                    },
                    ...
                ],
                ...
            }
        }

    Параметры:
        wardrobe: словарь с гардеробом

    Возвращает:
        список ошибок (пустой, если структура корректна)
    """
    errors: list[str] = []

    if not isinstance(wardrobe, dict):
        return ["Гардероб должен быть словарём (dict)."]

    categories = wardrobe.get("categories")
    if not isinstance(categories, dict):
        return ["Отсутствует или некорректен ключ 'categories'."]

    for cat_name, items in categories.items():
        if not isinstance(items, list):
            errors.append(f"Категория '{cat_name}' должна быть списком.")
            continue

        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(
                    f"Категория '{cat_name}'[{idx}]: элемент должен быть словарём."
                )
                continue

            # Проверка поля name
            if "name" not in item or not isinstance(item["name"], str):
                errors.append(
                    f"Категория '{cat_name}'[{idx}]: отсутствует или некорректно поле 'name'."
                )

            # Проверка temperature_range
            tr = item.get("temperature_range")
            if not isinstance(tr, dict):
                errors.append(
                    f"Категория '{cat_name}'[{idx}]: отсутствует или некорректно "
                    "поле 'temperature_range'."
                )
            else:
                t_min = tr.get("min")
                t_max = tr.get("max")
                if not isinstance(t_min, (int, float)):
                    errors.append(
                        f"Категория '{cat_name}'[{idx}]: "
                        "поле 'temperature_range.min' должно быть числом."
                    )
                if not isinstance(t_max, (int, float)):
                    errors.append(
                        f"Категория '{cat_name}'[{idx}]: "
                        "поле 'temperature_range.max' должно быть числом."
                    )
                if isinstance(t_min, (int, float)) and isinstance(t_max, (int, float)):
                    if t_min > t_max:
                        errors.append(
                            f"Категория '{cat_name}'[{idx}]: "
                            "'temperature_range.min' больше 'temperature_range.max'."
                        )

            # Проверка material
            if "material" not in item or not isinstance(item["material"], str):
                errors.append(
                    f"Категория '{cat_name}'[{idx}]: "
                    "отсутствует или некорректно поле 'material'."
                )

    return errors


# ─── Подбор вещей по погоде ──────────────────────────────────────────────────


def _temperature_in_range(temp: float, item: dict[str, Any]) -> bool:
    """Проверяет, попадает ли температура в диапазон вещи."""
    tr = item["temperature_range"]
    return tr["min"] <= temp <= tr["max"]


def _conditions_match(precipitation: str, wind_speed: float, item: dict[str, Any]) -> bool:
    """
    Проверяет, совпадают ли погодные условия с вещью.

    Логика:
    - Если осадки "дождь" — подходят вещи из водонепроницаемых материалов
      (резина, нейлон, полиэстер) или с пометкой "дождь" в названии.
    - Если ветер > 5 м/с — подходят ветровки или вещи из плотных материалов.
    - Если "ясно" — никаких дополнительных ограничений.
    """
    name_lower = item["name"].lower()
    material_lower = item.get("material", "").lower()

    # Учёт дождя
    if precipitation == "дождь":
        rain_keywords = ["резина", "нейлон", "полиэстер", "дождь", "дождевик"]
        if not any(kw in name_lower or kw in material_lower for kw in rain_keywords):
            return False

    # Учёт сильного ветра
    if wind_speed > 5.0:
        wind_keywords = ["ветровка", "нейлон", "полиэстер", "кожа"]
        if not any(kw in name_lower or kw in material_lower for kw in wind_keywords):
            return False

    return True


def pick_clothing(
    weather: dict[str, Any],
    wardrobe: dict[str, Any],
) -> dict[str, Any]:
    """
    Подбирает вещи из гардероба под заданную погоду.

    Параметры:
        weather: словарь с прогнозом погоды (ключи: temp_day, temp_night,
                 precipitation, wind_speed)
        wardrobe: словарь с гардеробом (структура: {categories: {...}})

    Возвращает:
        словарь вида {category_name: [list_of_matching_items]}
        Если для категории нет подходящих вещей — значение "нет подходящей одежды".
    """
    # Берём среднюю температуру за сутки как репрезентативную
    avg_temp = (weather["temp_day"] + weather["temp_night"]) / 2.0
    precipitation = weather["precipitation"]
    wind_speed = weather["wind_speed"]

    result: dict[str, Any] = {}
    categories = wardrobe.get("categories", {})

    for cat_name, items in categories.items():
        matching = []
        for item in items:
            if _temperature_in_range(avg_temp, item) and _conditions_match(
                precipitation, wind_speed, item
            ):
                matching.append(item["name"])

        if matching:
            result[cat_name] = matching
        else:
            result[cat_name] = "нет подходящей одежды"

    return result