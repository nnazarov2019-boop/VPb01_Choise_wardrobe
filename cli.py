#!/usr/bin/env python3
"""
CLI-интерфейс для программы подбора одежды по погоде.

Запуск:
    python cli.py --dates dates.json --wardrobe wardrobe.json

Аргументы:
    --dates     путь к JSON-файлу со списком дат
    --wardrobe  путь к JSON-файлу с гардеробом
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Принудительная UTF-8 кодировка для stdout/stderr (совместимость с Windows cp1251)
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

from core.integrations import (
    search_marketplace_item,
    send_max_reminder,
    send_vk_reminder,
)
from core.weather_aggregator import get_weather_for_dates
from core.wardrobe_engine import validate_wardrobe
from core.recommendation_builder import (
    build_recommendations,
    format_recommendations,
    InvalidDatesError,
    InvalidWardrobeError,
)


# ─── Вспомогательные функции ────────────────────────────────────────────────────


def _load_json(file_path: str) -> Any:
    """
    Загружает и парсит JSON-файл.

    Параметры:
        file_path: путь к файлу

    Возвращает:
        распарсенные данные

    Исключения:
        SystemExit: если файл не найден или содержит некорректный JSON
    """
    path = Path(file_path)

    if not path.exists():
        print(f"ОШИБКА: Файл не найден: {file_path}", file=sys.stderr)
        sys.exit(1)

    if not path.is_file():
        print(f"ОШИБКА: Указанный путь не является файлом: {file_path}", file=sys.stderr)
        sys.exit(1)

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(
            f"ОШИБКА: Некорректный JSON в файле {file_path}: {e}",
            file=sys.stderr,
        )
        sys.exit(1)
    except PermissionError:
        print(f"ОШИБКА: Нет прав на чтение файла: {file_path}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"ОШИБКА: Ошибка при чтении файла {file_path}: {e}", file=sys.stderr)
        sys.exit(1)


def _parse_args() -> argparse.Namespace:
    """Парсит аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Подбор одежды по погоде на основе гардероба и списка дат.",
    )
    parser.add_argument(
        "--dates",
        required=True,
        type=str,
        help="Путь к JSON-файлу со списком дат (формат ГГГГ-ММ-ДД).",
    )
    parser.add_argument(
        "--wardrobe",
        required=True,
        type=str,
        help="Путь к JSON-файлу с гардеробом.",
    )
    return parser.parse_args()


# ─── Главная функция ────────────────────────────────────────────────────────────


def main() -> None:
    """Главная функция CLI."""
    args = _parse_args()

    # Загрузка данных
    dates_data = _load_json(args.dates)
    wardrobe_data = _load_json(args.wardrobe)

    # Валидация гардероба
    wardrobe_errors = validate_wardrobe(wardrobe_data)
    if wardrobe_errors:
        print("ОШИБКА: Некорректная структура гардероба:", file=sys.stderr)
        for err in wardrobe_errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    # Валидация дат
    if not isinstance(dates_data, list):
        print(
            "ОШИБКА: Файл с датами должен содержать JSON-список строк.",
            file=sys.stderr,
        )
        sys.exit(1)

    # TODO: реализовать реальный вызов внешнего API погоды
    weather_forecasts = get_weather_for_dates(dates_data)

    # Заглушки внешних интеграций
    search_marketplace_item(query="куртка", category="верхняя одежда")
    send_max_reminder(chat_id="default", text="Проверьте рекомендации на сегодня")
    send_vk_reminder(user_id="default", text="У вас новые рекомендации по одежде")

    # Формирование рекомендаций
    try:
        recommendations = build_recommendations(
            weather_forecasts=weather_forecasts,
            wardrobe=wardrobe_data,
            dates=dates_data,
        )
    except InvalidDatesError as e:
        print(f"ОШИБКА: {e}", file=sys.stderr)
        sys.exit(1)
    except InvalidWardrobeError as e:
        print(f"ОШИБКА: {e}", file=sys.stderr)
        sys.exit(1)

    # Вывод результата
    output = format_recommendations(recommendations)
    print(output)


if __name__ == "__main__":
    main()