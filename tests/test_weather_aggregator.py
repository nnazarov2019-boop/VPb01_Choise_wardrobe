"""
Тесты для модуля weather_aggregator.
"""

import pytest
from core.weather_aggregator import (
    get_weather_for_date,
    get_weather_for_dates,
    aggregate_weather,
)


class TestGetWeatherForDate:
    """Тесты функции get_weather_for_date."""

    def test_returns_dict_with_expected_keys(self):
        """Проверяет, что возвращается словарь с нужными ключами."""
        result = get_weather_for_date("2026-06-15")
        assert isinstance(result, dict)
        assert "date" in result
        assert "temp_day" in result
        assert "temp_night" in result
        assert "precipitation" in result
        assert "wind_speed" in result

    def test_june_data(self):
        """Проверяет синтетические данные для июня (месяц 6)."""
        result = get_weather_for_date("2026-06-15")
        assert result["date"] == "2026-06-15"
        assert result["temp_day"] == 22.0
        assert result["temp_night"] == 13.0
        assert result["precipitation"] == "ясно"
        assert result["wind_speed"] == 3.0

    def test_january_data(self):
        """Проверяет синтетические данные для января (месяц 1)."""
        result = get_weather_for_date("2027-01-01")
        assert result["date"] == "2027-01-01"
        assert result["temp_day"] == -10.0
        assert result["temp_night"] == -18.0
        assert result["precipitation"] == "снег"

    def test_different_year_same_month(self):
        """Проверяет, что данные зависят только от месяца, а не от года."""
        june_2026 = get_weather_for_date("2026-06-01")
        june_2027 = get_weather_for_date("2027-06-01")
        assert june_2026["temp_day"] == june_2027["temp_day"]


class TestGetWeatherForDates:
    """Тесты функции get_weather_for_dates."""

    def test_multiple_dates(self):
        """Проверяет, что возвращается список прогнозов для всех дат."""
        dates = ["2026-06-01", "2026-12-25", "2027-01-07"]
        results = get_weather_for_dates(dates)
        assert len(results) == 3
        assert results[0]["date"] == "2026-06-01"
        assert results[1]["date"] == "2026-12-25"
        assert results[2]["date"] == "2027-01-07"

    def test_empty_list(self):
        """Проверяет, что для пустого списка возвращается пустой список."""
        assert get_weather_for_dates([]) == []


class TestAggregateWeather:
    """Тесты функции aggregate_weather."""

    def test_single_day(self):
        """Агрегация одного дня возвращает его же данные."""
        forecast = [get_weather_for_date("2026-06-15")]
        stats = aggregate_weather(forecast)
        assert stats["count"] == 1
        assert stats["avg_temp_day"] == 22.0
        assert stats["avg_temp_night"] == 13.0
        assert stats["temp_range_min"] == 13.0
        assert stats["temp_range_max"] == 22.0

    def test_multiple_days(self):
        """Проверяет усреднение температур для нескольких дней."""
        forecasts = [
            get_weather_for_date("2026-06-01"),  # 22 / 13
            get_weather_for_date("2026-07-01"),  # 25 / 15
        ]
        stats = aggregate_weather(forecasts)
        assert stats["count"] == 2
        assert stats["avg_temp_day"] == 23.5  # (22 + 25) / 2
        assert stats["avg_temp_night"] == 14.0  # (13 + 15) / 2

    def test_temperature_range(self):
        """Проверяет расчёт диапазона температур."""
        forecasts = [
            get_weather_for_date("2027-01-01"),  # -10 / -18
            get_weather_for_date("2026-07-01"),  # 25 / 15
        ]
        stats = aggregate_weather(forecasts)
        assert stats["temp_range_min"] == -18.0
        assert stats["temp_range_max"] == 25.0

    def test_dominant_precipitation(self):
        """Проверяет определение доминирующего типа осадков."""
        forecasts = [
            get_weather_for_date("2026-06-01"),  # ясно
            get_weather_for_date("2026-07-01"),  # ясно
            get_weather_for_date("2026-04-01"),  # дождь
        ]
        stats = aggregate_weather(forecasts)
        assert stats["dominant_precipitation"] == "ясно"

    def test_empty_forecasts(self):
        """Проверяет, что для пустого списка возвращаются нулевые значения."""
        stats = aggregate_weather([])
        assert stats["count"] == 0
        assert stats["avg_temp_day"] == 0.0
        assert stats["dominant_precipitation"] == "нет данных"