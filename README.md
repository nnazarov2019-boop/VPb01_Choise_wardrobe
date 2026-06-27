# VPb01 — Учебный проект "Подбор одежды по погоде"

## Описание

Проект для подбора одежды на основе погодных условий.  
Первая итерация — только структура и базовые файлы.

## Быстрый старт

### 1. Создание виртуального окружения

```bash
python -m venv .venv
```

### 2. Активация виртуального окружения

**Windows (PowerShell / cmd):**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

## Запуск режимов

### CLI (командная строка)

```bash
python -m core.cli
```

> *Заглушка — будет реализовано в следующих итерациях.*

### GUI (графический интерфейс)

```bash
python -m gui.app
```

> *Заглушка — будет реализовано в следующих итерациях.*

### Flask (веб-интерфейс)

```bash
python app.py
```

или

```bash
flask run
```

После запуска откройте в браузере: http://127.0.0.1:5000

#### Проверка через curl

```bash
curl -X POST http://127.0.0.1:5000/recommend ^
  -H "Content-Type: application/json" ^
  -d "{\"dates\":[\"2026-06-01\",\"2026-12-25\"],\"wardrobe\":{\"categories\":{\"headwear\":[{\"name\":\"Кепка\",\"temperature_range\":{\"min\":10,\"max\":30},\"material\":\"хлопок\"},{\"name\":\"Шапка зимняя\",\"temperature_range\":{\"min\":-30,\"max\":-5},\"material\":\"шерсть\"}],\"outerwear\":[{\"name\":\"Ветровка\",\"temperature_range\":{\"min\":10,\"max\":20},\"material\":\"нейлон\"},{\"name\":\"Пуховик\",\"temperature_range\":{\"min\":-30,\"max\":-10},\"material\":\"пух\"}]}}}"
```

#### Пример JSON-запроса

```json
{
    "dates": ["2026-06-01", "2026-12-25"],
    "wardrobe": {
        "categories": {
            "headwear": [
                { "name": "Кепка", "temperature_range": { "min": 10, "max": 30 }, "material": "хлопок" },
                { "name": "Шапка зимняя", "temperature_range": { "min": -30, "max": -5 }, "material": "шерсть" }
            ],
            "outerwear": [
                { "name": "Ветровка", "temperature_range": { "min": 10, "max": 20 }, "material": "нейлон" },
                { "name": "Пуховик", "temperature_range": { "min": -30, "max": -10 }, "material": "пух" }
            ]
        }
    }
}
```

#### Пример JSON-ответа

```json
{
    "success": true,
    "data": [
        {
            "date": "2026-06-01",
            "weather": {
                "temp_day": 22.0,
                "temp_night": 13.0,
                "precipitation": "ясно",
                "wind_speed": 3.0
            },
            "recommendations": [
                {
                    "category": "headwear",
                    "item": "Кепка",
                    "explanation": "Кепка — подходит для температуры 17.5°C."
                },
                {
                    "category": "outerwear",
                    "item": "Ветровка",
                    "explanation": "Ветровка — подходит для температуры 17.5°C."
                }
            ],
            "missing_categories": [],
            "shopping_list": []
        }
    ]
}
```

## Структура проекта

```
VPb01/
├── core/                  # Ядро: логика подбора одежды
├── gui/                   # Интерфейсы: GUI (tkinter) и Flask
├── tests/                 # Тесты
├── config.py              # Базовые настройки
├── wardrobe_example.json  # Пример гардероба
├── dates_example.json     # Пример дат
├── requirements.txt       # Зависимости
└── README.md              # Этот файл