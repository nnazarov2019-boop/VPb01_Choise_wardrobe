"""
Модуль агрегации прогноза погоды.

Содержит функцию-заглушку, возвращающую синтетические данные о погоде
для списка дат, и функции статистической агрегации.
"""

from typing import Any
from datetime import datetime


# Синтетические данные о погоде: ключ — месяц (1-12),
# значение — (температура_днём, температура_ночью, тип_осадков, скорость_ветра_м/с)
# TODO: реализовать реальный вызов внешнего API погоды
_SYNTHETIC_WEATHER_MAP: dict[int, tuple[float, float, str, float]] = {
    1:  (-10.0, -18.0, "снег", 4.0),
    2:  (-8.0,  -15.0, "снег", 3.5),
    3:  (-2.0,  -8.0,  "снег", 4.5),
    4:  (8.0,   1.0,   "дождь", 5.0),
    5:  (16.0,  8.0,   "дождь", 4.0),
    6:  (22.0,  13.0,  "ясно", 3.0),
    7:  (25.0,  15.0,  "ясно", 2.5),
    8:  (23.0,  13.0,  "ясно", 3.0),
    9:  (16.0,  8.0,   "дождь", 4.0),
    10: (8.0,   2.0,   "дождь", 5.0),
    11: (0.0,   -5.0,  "снег", 4.5),
    12: (-7.0,  -14.0, "снег", 4.0),
}


def get_weather_for_date(date_str: str) -> dict[str, Any]:
    """
    Возвращает синтетический прогноз погоды для указанной даты.

    Параметры:
        date_str: строка с датой в формате ГГГГ-ММ-ДД

    Возвращает:
        словарь с ключами:
            - date: исходная дата
            - temp_day: температура днём (°C)
            - temp_night: температура ночью (°C)
            - precipitation: тип осадков
            - wind_speed: скорость ветра (м/с)

    TODO: реализовать реальный вызов внешнего API погоды
    """
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    month = dt.month
    data = _SYNTHETIC_WEATHER_MAP[month]

    return {
        "date": date_str,
        "temp_day": data[0],
        "temp_night": data[1],
        "precipitation": data[2],
        "wind_speed": data[3],
    }


def get_weather_for_dates(dates: list[str]) -> list[dict[str, Any]]:
    """
    Возвращает прогноз погоды для списка дат.

    Параметры:
        dates: список строк с датами в формате ГГГГ-ММ-ДД

    Возвращает:
        список словарей с прогнозами для каждой даты
    """
    return [get_weather_for_date(d) for d in dates]


# ─── Статистическая агрегация ────────────────────────────────────────────────


def aggregate_weather(forecasts: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Выполняет статистическую агрегацию списка прогнозов.

    Параметры:
        forecasts: список словарей с прогнозами (результат get_weather_for_dates)

    Возвращает:
        словарь со статистиками:
            - avg_temp_day: средняя дневная температура
            - avg_temp_night: средняя ночная температура
            - temp_range_min: минимальная температура за период (из дневных/ночных)
            - temp_range_max: максимальная температура за период (из дневных/ночных)
            - dominant_precipitation: доминирующий тип осадков
            - avg_wind_speed: средняя скорость ветра
            - count: количество дней в выборке
    """
    if not forecasts:
        return {
            "avg_temp_day": 0.0,
            "avg_temp_night": 0.0,
            "temp_range_min": 0.0,
            "temp_range_max": 0.0,
            "dominant_precipitation": "нет данных",
            "avg_wind_speed": 0.0,
            "count": 0,
        }

    count = len(forecasts)

    sum_day = sum(f["temp_day"] for f in forecasts)
    sum_night = sum(f["temp_night"] for f in forecasts)
    sum_wind = sum(f["wind_speed"] for f in forecasts)

    all_temps = []
    precip_counter: dict[str, int] = {}

    for f in forecasts:
        all_temps.append(f["temp_day"])
        all_temps.append(f["temp_night"])
        p = f["precipitation"]
        precip_counter[p] = precip_counter.get(p, 0) + 1

    avg_temp_day = round(sum_day / count, 1)
    avg_temp_night = round(sum_night / count, 1)
    avg_wind_speed = round(sum_wind / count, 1)

    temp_range_min = min(all_temps)
    temp_range_max = max(all_temps)

    dominant_precipitation = max(precip_counter, key=precip_counter.get)

    return {
        "avg_temp_day": avg_temp_day,
        "avg_temp_night": avg_temp_night,
        "temp_range_min": temp_range_min,
        "temp_range_max": temp_range_max,
        "dominant_precipitation": dominant_precipitation,
        "avg_wind_speed": avg_wind_speed,
        "count": count,
    }