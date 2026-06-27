"""
Тесты для модуля wardrobe_engine.
"""

import json
import pytest
from core.wardrobe_engine import validate_wardrobe, pick_clothing


# ─── Фикстуры ─────────────────────────────────────────────────────────────────


@pytest.fixture
def valid_wardrobe():
    """Корректный гардероб из wardrobe_example.json."""
    with open("wardrobe_example.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sunny_weather():
    """Погода: ясно, тепло (июнь)."""
    return {
        "temp_day": 22.0,
        "temp_night": 13.0,
        "precipitation": "ясно",
        "wind_speed": 3.0,
    }


@pytest.fixture
def rainy_weather():
    """Погода: дождь, прохладно (апрель)."""
    return {
        "temp_day": 8.0,
        "temp_night": 1.0,
        "precipitation": "дождь",
        "wind_speed": 5.0,
    }


@pytest.fixture
def cold_weather():
    """Погода: снег, мороз (январь)."""
    return {
        "temp_day": -10.0,
        "temp_night": -18.0,
        "precipitation": "снег",
        "wind_speed": 4.0,
    }


@pytest.fixture
def windy_weather():
    """Погода: сильный ветер, прохладно."""
    return {
        "temp_day": 12.0,
        "temp_night": 5.0,
        "precipitation": "ясно",
        "wind_speed": 7.0,
    }


# ─── Тесты валидации ─────────────────────────────────────────────────────────


class TestValidateWardrobe:
    """Тесты функции validate_wardrobe."""

    def test_valid_wardrobe_returns_no_errors(self, valid_wardrobe):
        """Корректный гардероб не должен содержать ошибок."""
        errors = validate_wardrobe(valid_wardrobe)
        assert errors == []

    def test_invalid_type(self):
        """Если передан не словарь — ошибка."""
        errors = validate_wardrobe("not a dict")
        assert len(errors) > 0

    def test_missing_categories(self):
        """Если нет ключа categories — ошибка."""
        errors = validate_wardrobe({})
        assert len(errors) > 0

    def test_invalid_temperature_range(self):
        """Если min > max — ошибка."""
        wardrobe = {
            "categories": {
                "test": [
                    {
                        "name": "Вещь",
                        "temperature_range": {"min": 30, "max": -10},
                        "material": "хлопок",
                    }
                ]
            }
        }
        errors = validate_wardrobe(wardrobe)
        assert any("min" in e and "max" in e for e in errors)

    def test_missing_item_name(self):
        """Если у вещи нет name — ошибка."""
        wardrobe = {
            "categories": {
                "test": [
                    {
                        "temperature_range": {"min": 0, "max": 10},
                        "material": "хлопок",
                    }
                ]
            }
        }
        errors = validate_wardrobe(wardrobe)
        assert any("name" in e for e in errors)

    def test_missing_material(self):
        """Если у вещи нет material — ошибка."""
        wardrobe = {
            "categories": {
                "test": [
                    {
                        "name": "Вещь",
                        "temperature_range": {"min": 0, "max": 10},
                    }
                ]
            }
        }
        errors = validate_wardrobe(wardrobe)
        assert any("material" in e for e in errors)


# ─── Тесты подбора одежды ────────────────────────────────────────────────────


class TestPickClothing:
    """Тесты функции pick_clothing."""

    def test_pick_for_sunny_warm(self, valid_wardrobe, sunny_weather):
        """
        В тёплую солнечную погоду (средняя температура 17.5°C) должны подойти:
        - headwear: Кепка (10..30)
        - outerwear: Ветровка (10..20)
        - footwear: Кроссовки (10..30)
        - accessories: Солнцезащитные очки (15..40)
        Панама (20..40) не подходит — средняя температура 17.5 < 20.
        """
        result = pick_clothing(sunny_weather, valid_wardrobe)
        assert "Кепка" in result["headwear"]
        assert "Ветровка" in result["outerwear"]
        assert "Кроссовки" in result["footwear"]
        assert "Солнцезащитные очки" in result["accessories"]

    def test_pick_for_cold(self, valid_wardrobe, cold_weather):
        """
        В морозную погоду должны подойти:
        - headwear: Шапка зимняя
        - outerwear: Пуховик
        - footwear: Валенки, Ботинки зимние
        - accessories: Шарф, Перчатки
        """
        result = pick_clothing(cold_weather, valid_wardrobe)
        assert "Шапка зимняя" in result["headwear"]
        assert "Пуховик" in result["outerwear"]
        assert "Валенки" in result["footwear"]
        assert "Шарф" in result["accessories"]
        assert "Перчатки" in result["accessories"]

    def test_pick_for_rain(self, valid_wardrobe, rainy_weather):
        """
        В дождливую погоду (средняя температура 4.5°C) должны подойти:
        - outerwear: Куртка демисезонная (-5..10, полиэстер)
        Резиновые сапоги (5..20) не подходят — средняя температура 4.5 < 5.
        """
        result = pick_clothing(rainy_weather, valid_wardrobe)
        assert "Куртка демисезонная" in result["outerwear"]
        assert result["footwear"] == "нет подходящей одежды"

    def test_no_matching_clothing(self, valid_wardrobe):
        """
        При экстремальной температуре вне всех диапазонов
        должна вернуться строка 'нет подходящей одежды'.
        """
        extreme_weather = {
            "temp_day": 50.0,
            "temp_night": 45.0,
            "precipitation": "ясно",
            "wind_speed": 1.0,
        }
        result = pick_clothing(extreme_weather, valid_wardrobe)
        for category, value in result.items():
            assert value == "нет подходящей одежды", (
                f"Категория '{category}' должна быть пуста"
            )

    def test_windy_weather(self, valid_wardrobe, windy_weather):
        """
        При сильном ветре (средняя температура 8.5°C) должны подойти:
        - outerwear: Куртка демисезонная (-5..10, полиэстер)
        Ветровка (10..20) не подходит — средняя температура 8.5 < 10.
        """
        result = pick_clothing(windy_weather, valid_wardrobe)
        assert "Куртка демисезонная" in result["outerwear"]

    def test_returns_dict_with_all_categories(self, valid_wardrobe, sunny_weather):
        """Результат должен содержать все категории из гардероба."""
        result = pick_clothing(sunny_weather, valid_wardrobe)
        expected_categories = {"headwear", "outerwear", "footwear", "accessories"}
        assert set(result.keys()) == expected_categories