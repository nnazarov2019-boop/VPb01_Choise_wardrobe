"""
Тесты для модуля recommendation_builder.

Проверяют:
- Валидацию входных данных (даты, гардероб)
- Нормальный подбор вещей
- Отсутствие подходящих вещей
- Крайние температуры
- Форматирование вывода
"""

from __future__ import annotations

import json
import os
import sys

import pytest

# Добавляем корень проекта в sys.path для импорта
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.recommendation_builder import (
    InvalidDatesError,
    InvalidWardrobeError,
    build_recommendations,
    format_recommendations,
    validate_dates,
    validate_wardrobe_data,
)


# ─── Фикстуры ──────────────────────────────────────────────────────────────────


@pytest.fixture
def sample_wardrobe() -> dict:
    """Корректный гардероб для тестов."""
    return {
        "categories": {
            "headwear": [
                {
                    "name": "Шапка зимняя",
                    "temperature_range": {"min": -30, "max": -5},
                    "material": "шерсть",
                },
                {
                    "name": "Кепка",
                    "temperature_range": {"min": 10, "max": 30},
                    "material": "хлопок",
                },
            ],
            "outerwear": [
                {
                    "name": "Пуховик",
                    "temperature_range": {"min": -30, "max": -10},
                    "material": "пух",
                },
                {
                    "name": "Ветровка",
                    "temperature_range": {"min": 10, "max": 20},
                    "material": "нейлон",
                },
            ],
            "footwear": [
                {
                    "name": "Валенки",
                    "temperature_range": {"min": -30, "max": -10},
                    "material": "войлок",
                },
                {
                    "name": "Кроссовки",
                    "temperature_range": {"min": 10, "max": 30},
                    "material": "текстиль",
                },
            ],
        }
    }


@pytest.fixture
def summer_weather() -> list[dict]:
    """Прогноз для летнего дня (июнь, ~22°C днём, ясно)."""
    return [
        {
            "date": "2026-06-15",
            "temp_day": 22.0,
            "temp_night": 13.0,
            "precipitation": "ясно",
            "wind_speed": 3.0,
        }
    ]


@pytest.fixture
def winter_weather() -> list[dict]:
    """Прогноз для зимнего дня (январь, -10°C днём, снег)."""
    return [
        {
            "date": "2027-01-01",
            "temp_day": -10.0,
            "temp_night": -18.0,
            "precipitation": "снег",
            "wind_speed": 4.0,
        }
    ]


@pytest.fixture
def rainy_weather() -> list[dict]:
    """Прогноз для дождливого дня (апрель, +8°C, дождь, ветер)."""
    return [
        {
            "date": "2026-04-10",
            "temp_day": 8.0,
            "temp_night": 1.0,
            "precipitation": "дождь",
            "wind_speed": 5.0,
        }
    ]


@pytest.fixture
def extreme_cold_weather() -> list[dict]:
    """Прогноз для экстремально холодного дня (-30°C)."""
    return [
        {
            "date": "2027-01-15",
            "temp_day": -30.0,
            "temp_night": -35.0,
            "precipitation": "снег",
            "wind_speed": 2.0,
        }
    ]


@pytest.fixture
def extreme_hot_weather() -> list[dict]:
    """Прогноз для экстремально жаркого дня (+40°C)."""
    return [
        {
            "date": "2026-07-15",
            "temp_day": 40.0,
            "temp_night": 25.0,
            "precipitation": "ясно",
            "wind_speed": 1.0,
        }
    ]


# ─── Тесты валидации дат ───────────────────────────────────────────────────────


class TestValidateDates:
    """Тесты функции validate_dates."""

    def test_valid_dates(self) -> None:
        """Корректный список дат проходит валидацию."""
        dates = ["2026-06-01", "2026-12-25", "2027-01-01"]
        result = validate_dates(dates)
        assert result == dates

    def test_empty_list(self) -> None:
        """Пустой список дат вызывает исключение."""
        with pytest.raises(InvalidDatesError, match="не должен быть пустым"):
            validate_dates([])

    def test_not_a_list(self) -> None:
        """Передача не списка вызывает исключение."""
        with pytest.raises(InvalidDatesError, match="должны быть переданы в виде списка"):
            validate_dates("2026-06-01")  # type: ignore[arg-type]

    def test_invalid_format(self) -> None:
        """Дата в неверном формате вызывает исключение."""
        with pytest.raises(InvalidDatesError, match="не соответствует формату"):
            validate_dates(["2026-06-01", "01-06-2026"])

    def test_non_string_element(self) -> None:
        """Нестроковый элемент в списке дат вызывает исключение."""
        with pytest.raises(InvalidDatesError, match="должна быть строкой"):
            validate_dates(["2026-06-01", 12345])  # type: ignore[list-item]


# ─── Тесты валидации гардероба ─────────────────────────────────────────────────


class TestValidateWardrobeData:
    """Тесты функции validate_wardrobe_data."""

    def test_valid_wardrobe(self, sample_wardrobe: dict) -> None:
        """Корректный гардероб проходит валидацию."""
        # Не должно быть исключения
        validate_wardrobe_data(sample_wardrobe)

    def test_not_a_dict(self) -> None:
        """Передача не словаря вызывает исключение."""
        with pytest.raises(InvalidWardrobeError, match="должен быть словарём"):
            validate_wardrobe_data("not a dict")  # type: ignore[arg-type]

    def test_missing_categories(self) -> None:
        """Отсутствие ключа 'categories' вызывает исключение."""
        with pytest.raises(InvalidWardrobeError, match="ключ 'categories'"):
            validate_wardrobe_data({"items": []})

    def test_invalid_item_structure(self) -> None:
        """Элемент гардероба без обязательных полей вызывает исключение."""
        invalid = {
            "categories": {
                "headwear": [
                    {"name": "Шапка"},  # нет temperature_range и material
                ]
            }
        }
        with pytest.raises(InvalidWardrobeError):
            validate_wardrobe_data(invalid)


# ─── Тесты сборки рекомендаций ─────────────────────────────────────────────────


class TestBuildRecommendations:
    """Тесты функции build_recommendations."""

    def test_summer_day(self, sample_wardrobe: dict, summer_weather: list[dict]) -> None:
        """Летний день: подбираются лёгкие вещи."""
        result = build_recommendations(summer_weather, sample_wardrobe)
        assert len(result) == 1
        day = result[0]

        assert day["date"] == "2026-06-15"
        assert len(day["recommendations"]) > 0

        # Проверяем, что есть кепка (средняя температура ~17.5°C)
        rec_names = [r["item"] for r in day["recommendations"]]
        assert "Кепка" in rec_names
        assert "Кроссовки" in rec_names

        # Для лета не должно быть зимних вещей
        assert "Шапка зимняя" not in rec_names
        assert "Пуховик" not in rec_names
        assert "Валенки" not in rec_names

        # У всех рекомендаций есть пояснение
        for rec in day["recommendations"]:
            assert "explanation" in rec
            assert len(rec["explanation"]) > 0

    def test_winter_day(self, sample_wardrobe: dict, winter_weather: list[dict]) -> None:
        """Зимний день: подбираются тёплые вещи."""
        result = build_recommendations(winter_weather, sample_wardrobe)
        assert len(result) == 1
        day = result[0]

        rec_names = [r["item"] for r in day["recommendations"]]
        assert "Шапка зимняя" in rec_names
        assert "Пуховик" in rec_names
        assert "Валенки" in rec_names

        # Летние вещи не должны подойти
        assert "Кепка" not in rec_names
        assert "Кроссовки" not in rec_names

    def test_rainy_day(self, sample_wardrobe: dict, rainy_weather: list[dict]) -> None:
        """Дождливый день: проверка учёта осадков."""
        result = build_recommendations(rainy_weather, sample_wardrobe)
        assert len(result) == 1
        day = result[0]

        # Средняя температура ~4.5°C — демисезонная куртка должна подойти
        rec_names = [r["item"] for r in day["recommendations"]]

        # В гардеробе нет дождевых вещей для такой температуры,
        # но куртка демисезонная из полиэстера — должна подойти
        # (полиэстер в списке rain_keywords)
        # Однако в sample_wardrobe нет "Куртка демисезонная" — проверим missing
        # В sample_wardrobe есть только Пуховик (-30..-10) и Ветровка (10..20)
        # При ~4.5°C ни одна верхняя одежда не подходит по температуре
        # Значит outerwear будет в missing_categories

        assert "missing_categories" in day
        # Проверяем, что есть список покупок для отсутствующих категорий
        assert len(day["shopping_list"]) > 0

    def test_extreme_cold(
        self, sample_wardrobe: dict, extreme_cold_weather: list[dict]
    ) -> None:
        """Экстремальный холод: проверка граничных температур."""
        result = build_recommendations(extreme_cold_weather, sample_wardrobe)
        assert len(result) == 1
        day = result[0]

        # Средняя температура = (-30 + -35) / 2 = -32.5°C
        # Шапка зимняя: -30..-5 — не подходит (-32.5 < -30)
        # Пуховик: -30..-10 — не подходит (-32.5 < -30)
        # Валенки: -30..-10 — не подходит (-32.5 < -30)
        # Все категории должны быть в missing
        assert len(day["missing_categories"]) > 0
        assert len(day["shopping_list"]) > 0

    def test_extreme_hot(
        self, sample_wardrobe: dict, extreme_hot_weather: list[dict]
    ) -> None:
        """Экстремальная жара: проверка граничных температур."""
        result = build_recommendations(extreme_hot_weather, sample_wardrobe)
        assert len(result) == 1
        day = result[0]

        # Средняя температура = (40 + 25) / 2 = 32.5°C
        # Кепка: 10..30 — не подходит (32.5 > 30)
        # Ничего не подходит — все категории в missing
        assert len(day["missing_categories"]) > 0

    def test_empty_forecast(self, sample_wardrobe: dict) -> None:
        """Пустой список прогнозов возвращает пустой результат."""
        result = build_recommendations([], sample_wardrobe)
        assert result == []

    def test_invalid_wardrobe(self, summer_weather: list[dict]) -> None:
        """Некорректный гардероб вызывает исключение."""
        with pytest.raises(InvalidWardrobeError):
            build_recommendations(summer_weather, {"invalid": True})

    def test_with_dates_validation(
        self, sample_wardrobe: dict, summer_weather: list[dict]
    ) -> None:
        """Передача корректных дат в build_recommendations."""
        result = build_recommendations(
            summer_weather, sample_wardrobe, dates=["2026-06-15"]
        )
        assert len(result) == 1

    def test_with_invalid_dates(
        self, sample_wardrobe: dict, summer_weather: list[dict]
    ) -> None:
        """Передача некорректных дат вызывает исключение."""
        with pytest.raises(InvalidDatesError):
            build_recommendations(
                summer_weather, sample_wardrobe, dates=["invalid-date"]
            )

    def test_multiple_days(
        self, sample_wardrobe: dict, summer_weather: list[dict], winter_weather: list[dict]
    ) -> None:
        """Обработка нескольких дней."""
        forecasts = summer_weather + winter_weather
        result = build_recommendations(forecasts, sample_wardrobe)
        assert len(result) == 2
        assert result[0]["date"] == "2026-06-15"
        assert result[1]["date"] == "2027-01-01"

    def test_recommendations_have_explanations(
        self, sample_wardrobe: dict, summer_weather: list[dict]
    ) -> None:
        """У каждой рекомендации есть пояснение."""
        result = build_recommendations(summer_weather, sample_wardrobe)
        for day in result:
            for rec in day["recommendations"]:
                explanation = rec["explanation"]
                assert isinstance(explanation, str)
                assert len(explanation) > 10
                # Пояснение должно содержать температуру
                assert "°C" in explanation

    def test_shopping_list_format(
        self, sample_wardrobe: dict, extreme_cold_weather: list[dict]
    ) -> None:
        """Список покупок содержит категорию и температуру."""
        result = build_recommendations(extreme_cold_weather, sample_wardrobe)
        for day in result:
            for suggestion in day["shopping_list"]:
                assert "категории" in suggestion
                assert "°C" in suggestion
                assert "список покупок" in suggestion


# ─── Тесты форматирования ──────────────────────────────────────────────────────


class TestFormatRecommendations:
    """Тесты функции format_recommendations."""

    def test_empty(self) -> None:
        """Пустой список возвращает сообщение."""
        text = format_recommendations([])
        assert "Нет данных" in text

    def test_contains_date(self, sample_wardrobe: dict, summer_weather: list[dict]) -> None:
        """Форматированный вывод содержит дату."""
        recs = build_recommendations(summer_weather, sample_wardrobe)
        text = format_recommendations(recs)
        assert "2026-06-15" in text

    def test_contains_recommendations(
        self, sample_wardrobe: dict, summer_weather: list[dict]
    ) -> None:
        """Форматированный вывод содержит названия вещей."""
        recs = build_recommendations(summer_weather, sample_wardrobe)
        text = format_recommendations(recs)
        assert "Кепка" in text or "Кроссовки" in text

    def test_contains_shopping_list(
        self, sample_wardrobe: dict, extreme_cold_weather: list[dict]
    ) -> None:
        """Форматированный вывод содержит список покупок."""
        recs = build_recommendations(extreme_cold_weather, sample_wardrobe)
        text = format_recommendations(recs)
        assert "Список покупок" in text or "[Купить]" in text


# ─── Интеграционный тест с реальными данными ───────────────────────────────────


class TestIntegration:
    """Интеграционный тест с загрузкой данных из JSON-файлов."""

    def test_with_real_data_files(self) -> None:
        """Загрузка реальных примеров данных и проверка работы."""
        # Определяем пути к файлам относительно корня проекта
        base_dir = os.path.join(os.path.dirname(__file__), "..")

        wardrobe_path = os.path.join(base_dir, "wardrobe_example.json")
        dates_path = os.path.join(base_dir, "dates_example.json")

        with open(wardrobe_path, encoding="utf-8") as f:
            wardrobe = json.load(f)

        with open(dates_path, encoding="utf-8") as f:
            dates = json.load(f)

        # Получаем погоду
        from core.weather_aggregator import get_weather_for_dates

        forecasts = get_weather_for_dates(dates)

        # Строим рекомендации
        results = build_recommendations(forecasts, wardrobe, dates=dates)

        # Проверяем, что для каждой даты есть результат
        assert len(results) == len(dates)

        # Проверяем, что для летних дат есть рекомендации
        summer_results = [r for r in results if "06-" in r["date"] or "07-" in r["date"] or "08-" in r["date"]]
        for sr in summer_results:
            assert len(sr["recommendations"]) > 0

        # Проверяем, что для зимних дат есть рекомендации
        winter_results = [r for r in results if "12-" in r["date"] or "01-" in r["date"]]
        for wr in winter_results:
            assert len(wr["recommendations"]) > 0

        # Проверяем форматирование
        formatted = format_recommendations(results)
        assert isinstance(formatted, str)
        assert len(formatted) > 100