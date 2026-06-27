# VPb01 — Учебный проект "Подбор одежды по погоде"

## Описание

Проект для подбора одежды на основе погодных условий.
Ядро проекта (`core/`) содержит логику валидации гардероба, подбора вещей по температуре/осадкам/ветру и форматирования рекомендаций.
Доступны три интерфейса: CLI, GUI (Tkinter) и Flask (веб).

## Сделано мною на уроке
Просмотрена, прослушана и прочитана лекция.
Выполнены Задание 1 и Задание 2. Ответы лежат в файле Task_And_Answer\Exam.txt
Дополнительное задание выполнено в виде программы, описанной ниже.
На основании промпта, описанного в Task_And_Answer\Exam.txt, с помощью ИИ Алиса были синтезированы 8 промптов для пошаговой генерации кода.
Код был успешно сгенерирован с одной коррекцией.
Общее время генерации составило около 4 часов
---

## Сложности
Изначально вариант GUI не предполагался к реализации. Он получился случайно, поскольку я не точно употребил термин GUI. Я полагал, что весь проект будет сделан под flask, а ИИ понял GUI, как десктопную версию для ПК.
Сложность была преодолена путём прямого указания ИИ сделать то, что он сделал для GUI, для flask.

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

### 4. Подготовка JSON-файлов

В корне проекта находятся примеры:

- [`wardrobe_example.json`](wardrobe_example.json) — пример гардероба с категориями (headwear, outerwear, footwear, accessories)
- [`dates_example.json`](dates_example.json) — пример списка дат

Вы можете использовать их напрямую или создать свои по тому же формату.

---

## Запуск режимов

### CLI (командная строка)

CLI-интерфейс принимает два обязательных аргумента: путь к файлу с датами и путь к файлу с гардеробом.

```bash
# Активируйте виртуальное окружение (см. шаг 2)
# Установите зависимости (см. шаг 3)

# Запуск с примерами
python cli.py --dates dates_example.json --wardrobe wardrobe_example.json

# Запуск со своими файлами
python cli.py --dates my_dates.json --wardrobe my_wardrobe.json
```

**Формат файла дат** (`dates_example.json`):
```json
["2026-06-01", "2026-06-15", "2026-12-25"]
```

**Формат файла гардероба** (`wardrobe_example.json`):
```json
{
    "categories": {
        "headwear": [
            { "name": "Кепка", "temperature_range": { "min": 10, "max": 30 }, "material": "хлопок" }
        ],
        "outerwear": [
            { "name": "Ветровка", "temperature_range": { "min": 10, "max": 20 }, "material": "нейлон" }
        ]
    }
}
```

---

### GUI (графический интерфейс Tkinter)

GUI-интерфейс предоставляет окно с календарём для выбора дат, загрузкой гардероба из JSON и выводом рекомендаций.

```bash
# Активируйте виртуальное окружение
# Установите зависимости (включая tkcalendar)

python gui/main.py
```

**Возможности GUI:**
- Выбор диапазона дат через календарь (DateEntry из tkcalendar)
- Загрузка гардероба из JSON-файла (кнопка "Обзор..." или ручной ввод пути)
- Кнопка "Получить рекомендации" — вызов ядра и вывод результата
- Кнопка "Очистить вывод"
- Цветовая индикация статуса загрузки гардероба

---

### Flask (веб-интерфейс)

Веб-интерфейс доступен через браузер. Загрузите гардероб через форму, выберите даты и получите рекомендации.

```bash
# Активируйте виртуальное окружение
# Установите зависимости (включая flask)

# Вариант 1: через python
python app.py

# Вариант 2: через flask
flask run
```

После запуска откройте в браузере: http://127.0.0.1:5000

**Маршруты Flask:**

| Маршрут | Метод | Описание |
|---------|-------|----------|
| `/` | GET | HTML-форма с календарём и загрузкой гардероба |
| `/upload-wardrobe` | POST | Загрузка JSON-файла гардероба (multipart/form-data, поле `file`) |
| `/recommend-form` | POST | Получение рекомендаций (JSON: `{"dates": [...], "wardrobe": {...}}`) |

**Проверка через curl:**

```bash
curl -X POST http://127.0.0.1:5000/recommend ^
  -H "Content-Type: application/json" ^
  -d "{\"dates\":[\"2026-06-01\",\"2026-12-25\"],\"wardrobe\":{\"categories\":{\"headwear\":[{\"name\":\"Кепка\",\"temperature_range\":{\"min\":10,\"max\":30},\"material\":\"хлопок\"},{\"name\":\"Шапка зимняя\",\"temperature_range\":{\"min\":-30,\"max\":-5},\"material\":\"шерсть\"}],\"outerwear\":[{\"name\":\"Ветровка\",\"temperature_range\":{\"min\":10,\"max\":20},\"material\":\"нейлон\"},{\"name\":\"Пуховик\",\"temperature_range\":{\"min\":-30,\"max\":-10},\"material\":\"пух\"}]}}}"
```

**Пример JSON-запроса:**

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

**Пример JSON-ответа:**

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

---

## Структура проекта

```
VPb01/
├── core/                       # Ядро: логика подбора одежды
│   ├── integrations.py         # Заглушки внешних интеграций (Telegram, VK, Max, маркетплейсы)
│   ├── recommendation_builder.py # Сборка и форматирование рекомендаций
│   ├── wardrobe_engine.py      # Валидация гардероба и подбор вещей по погоде
│   └── weather_aggregator.py   # Агрегация погоды (синтетические данные)
├── gui/                        # GUI-интерфейс (Tkinter)
│   └── main.py                 # Окно с календарём, загрузкой гардероба и выводом
├── templates/                  # Шаблоны Flask
│   └── index.html              # HTML-форма с календарём и загрузкой гардероба
├── tests/                      # Тесты
│   ├── test_cli.py
│   ├── test_integrations.py
│   ├── test_recommendation_builder.py
│   ├── test_wardrobe_engine.py
│   └── test_weather_aggregator.py
├── app.py                      # Точка входа Flask-сервера
├── cli.py                      # Точка входа CLI-интерфейса
├── config.py                   # Базовые настройки (часовой пояс, единицы, пути)
├── wardrobe_example.json       # Пример гардероба
├── dates_example.json          # Пример дат
├── requirements.txt            # Зависимости
└── README.md                   # Этот файл
```

---

## Как коммитить и работать с ветками

### Рекомендуемые имена веток

| Ветка | Описание |
|-------|----------|
| `main` | Стабильная версия, готовая к деплою |
| `develop` | Интеграционная ветка для разработки |
| `feature/cli-input` | Разработка CLI-интерфейса |
| `feature/gui-calendar` | Разработка GUI с календарём |
| `feature/flask-web` | Разработка веб-интерфейса Flask |
| `feature/weather-api` | Подключение реального API погоды |
| `feature/integrations` | Реализация внешних интеграций (Telegram, VK и др.) |
| `feature/tests` | Добавление и доработка тестов |
| `fix/wardrobe-validation` | Исправление валидации гардероба |
| `refactor/core-logic` | Рефакторинг ядра |

### Примеры команд Git

```bash
# Создать новую ветку
git checkout -b feature/cli-input

# Переключиться на существующую ветку
git checkout develop

# Добавить изменения в коммит
git add cli.py
git commit -m "feat(cli): add date range validation"

# Отправить ветку в удалённый репозиторий
git push origin feature/cli-input

# Слить ветку в develop
git checkout develop
git merge feature/cli-input

# Удалить ветку после слияния
git branch -d feature/cli-input
```

### Рекомендации по сообщениям коммитов

Используйте [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` — новая функциональность
- `fix:` — исправление ошибки
- `refactor:` — рефакторинг без изменения функциональности
- `docs:` — документация
- `test:` — тесты
- `chore:` — обслуживание (зависимости, настройки)

Примеры:
```
feat(cli): add --dates and --wardrobe arguments
fix(gui): handle empty wardrobe file gracefully
docs(readme): add git branching section
test(core): add wardrobe validation tests
```

---

## Запуск тестов

```bash
# Активируйте виртуальное окружение
# Установите зависимости

pytest -v
```

---

## Примечания

- Погода в текущей версии — синтетическая (заглушка).
  TODO: реализовать реальный вызов внешнего API погоды.
- Внешние интеграции (Telegram, VK, Max, маркетплейсы) — заглушки.
  TODO: реализовать реальные вызовы API.
- Все заглушки помечены комментариями `# TODO: реализовать реальный вызов`.

## История коммитов
commit 248f7b191e9adc9b18627e323578ce2a09f05038 (HEAD -> master)
Author: n2mi <nicksx@rambler.ru>
Date:   Sat Jun 27 14:54:09 2026 +0300

    Оформление и подготовка для отчёта перед куратором

commit 280d1646042ac94fecec982f6254a3692d4b413e
Author: n2mi <nicksx@rambler.ru>
Date:   Sat Jun 27 14:06:20 2026 +0300

    Заглушки внешних интеграций: мессенджеры и маркетплейсы

commit 177250dea859faf3596fd8902c7120c59b2c349d
Author: n2mi <nicksx@rambler.ru>
Date:   Sat Jun 27 14:02:05 2026 +0300

    Версия GUI переделана под flask

commit e3ab4e4dccc03605d3d8bd5ddca2360ea4c23dc4
Author: n2mi <nicksx@rambler.ru>
Date:   Sat Jun 27 13:52:15 2026 +0300

    GUI на Tkinter: календарь, загрузка гардероба, вывод рекомендаций
