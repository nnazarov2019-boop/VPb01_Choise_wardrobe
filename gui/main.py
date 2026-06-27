#!/usr/bin/env python3
"""
GUI-интерфейс для программы подбора одежды по погоде.

Окно Tkinter с календарём для выбора дат, загрузкой гардероба из JSON
и выводом рекомендаций через ядро (core/).

Запуск:
    python gui/main.py
"""

import json
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from typing import Any

# Принудительная UTF-8 кодировка для stdout/stderr (совместимость с Windows cp1251)
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

# Добавляем корень проекта в sys.path для импорта core/
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

try:
    from tkcalendar import Calendar, DateEntry
except ImportError:
    Calendar = None  # type: ignore
    DateEntry = None  # type: ignore

from core.integrations import (
    search_marketplace_item,
    send_vk_reminder,
)
from core.weather_aggregator import get_weather_for_dates
from core.recommendation_builder import (
    build_recommendations,
    format_recommendations,
    InvalidDatesError,
    InvalidWardrobeError,
)


# ─── Константы ──────────────────────────────────────────────────────────────────

WINDOW_TITLE = "Подбор одежды по погоде"
WINDOW_GEOMETRY = "900x700"
PAD = 10
FONT_FAMILY = "Segoe UI"
FONT_SIZE = 10


# ─── Вспомогательные функции ────────────────────────────────────────────────────


def _load_json_file(file_path: str) -> Any:
    """
    Загружает и парсит JSON-файл.

    Параметры:
        file_path: путь к файлу

    Возвращает:
        распарсенные данные

    Исключения:
        FileNotFoundError: если файл не найден
        json.JSONDecodeError: если JSON некорректен
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {file_path}")

    if not path.is_file():
        raise FileNotFoundError(f"Указанный путь не является файлом: {file_path}")

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Главный класс приложения ───────────────────────────────────────────────────


class WardrobeApp:
    """
    Tkinter-приложение для подбора одежды по погоде.

    Виджеты:
        - Calendar (tkcalendar) для выбора диапазона дат
        - Поле ввода + кнопка для загрузки гардероба из JSON
        - Кнопка «Получить рекомендации»
        - Текстовое поле (Text) для вывода результатов
    """

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_GEOMETRY)
        self.root.minsize(700, 500)

        # Данные, загруженные из файлов
        self.wardrobe_data: Any = None
        self.dates_data: list[str] = []

        # Настройка стилей
        self._setup_styles()

        # Построение интерфейса
        self._build_widgets()

    # ─── Настройка стилей ───────────────────────────────────────────────────────

    def _setup_styles(self) -> None:
        """Настройка стилей ttk-виджетов."""
        style = ttk.Style()
        style.configure("TLabel", font=(FONT_FAMILY, FONT_SIZE))
        style.configure("TButton", font=(FONT_FAMILY, FONT_SIZE))
        style.configure("TFrame", padding=0)

    # ─── Построение интерфейса ──────────────────────────────────────────────────

    def _build_widgets(self) -> None:
        """Создаёт все виджеты интерфейса."""
        # Главный контейнер с отступами
        main_frame = ttk.Frame(self.root, padding=PAD)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ── Блок 1: Выбор дат (календарь) ──────────────────────────────────────
        date_frame = ttk.LabelFrame(main_frame, text="Выбор дат", padding=PAD)
        date_frame.pack(fill=tk.X, pady=(0, PAD))

        ttk.Label(
            date_frame,
            text="Выберите начальную и конечную дату для получения рекомендаций:",
        ).pack(anchor=tk.W, pady=(0, PAD // 2))

        # Подфрейм для двух DateEntry
        dates_entry_frame = ttk.Frame(date_frame)
        dates_entry_frame.pack(fill=tk.X, pady=(0, PAD // 2))

        ttk.Label(dates_entry_frame, text="От:").pack(side=tk.LEFT, padx=(0, 5))
        # TODO: реализовать реальный вызов для будущих интеграций
        self.start_date_entry = DateEntry(
            dates_entry_frame,
            width=12,
            font=(FONT_FAMILY, FONT_SIZE),
            background="darkblue",
            foreground="white",
            borderwidth=2,
            date_pattern="yyyy-mm-dd",
        )
        self.start_date_entry.pack(side=tk.LEFT, padx=(0, 20))

        ttk.Label(dates_entry_frame, text="До:").pack(side=tk.LEFT, padx=(0, 5))
        self.end_date_entry = DateEntry(
            dates_entry_frame,
            width=12,
            font=(FONT_FAMILY, FONT_SIZE),
            background="darkblue",
            foreground="white",
            borderwidth=2,
            date_pattern="yyyy-mm-dd",
        )
        self.end_date_entry.pack(side=tk.LEFT)

        # ── Блок 2: Загрузка гардероба ─────────────────────────────────────────
        wardrobe_frame = ttk.LabelFrame(
            main_frame, text="Загрузка гардероба", padding=PAD
        )
        wardrobe_frame.pack(fill=tk.X, pady=(0, PAD))

        path_row = ttk.Frame(wardrobe_frame)
        path_row.pack(fill=tk.X, pady=(0, PAD // 2))

        ttk.Label(path_row, text="Путь к JSON-файлу:").pack(
            side=tk.LEFT, padx=(0, 5)
        )
        self.wardrobe_path_var = tk.StringVar(value="wardrobe_example.json")
        self.wardrobe_path_entry = ttk.Entry(
            path_row, textvariable=self.wardrobe_path_var, font=(FONT_FAMILY, FONT_SIZE)
        )
        self.wardrobe_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        self.browse_button = ttk.Button(
            path_row, text="Обзор...", command=self._browse_wardrobe_file
        )
        self.browse_button.pack(side=tk.LEFT)

        self.load_wardrobe_button = ttk.Button(
            wardrobe_frame,
            text="Загрузить гардероб из JSON",
            command=self._load_wardrobe,
        )
        self.load_wardrobe_button.pack(anchor=tk.W)

        # Метка статуса загрузки гардероба
        self.wardrobe_status_var = tk.StringVar(value="Гардероб не загружен")
        self.wardrobe_status_label = ttk.Label(
            wardrobe_frame,
            textvariable=self.wardrobe_status_var,
            foreground="gray",
        )
        self.wardrobe_status_label.pack(anchor=tk.W, pady=(PAD // 2, 0))

        # ── Блок 3: Кнопка получения рекомендаций ──────────────────────────────
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(0, PAD))

        self.recommend_button = ttk.Button(
            action_frame,
            text="Получить рекомендации",
            command=self._get_recommendations,
        )
        self.recommend_button.pack(side=tk.LEFT)

        self.clear_button = ttk.Button(
            action_frame,
            text="Очистить вывод",
            command=self._clear_output,
        )
        self.clear_button.pack(side=tk.LEFT, padx=(PAD, 0))

        # ── Блок 4: Вывод результатов ──────────────────────────────────────────
        output_frame = ttk.LabelFrame(
            main_frame, text="Рекомендации", padding=PAD
        )
        output_frame.pack(fill=tk.BOTH, expand=True)

        text_frame = ttk.Frame(output_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.output_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", FONT_SIZE),
            relief=tk.SUNKEN,
            borderwidth=2,
            state=tk.DISABLED,
        )
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Скроллбар для текстового поля
        scrollbar = ttk.Scrollbar(
            text_frame, orient=tk.VERTICAL, command=self.output_text.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text.configure(yscrollcommand=scrollbar.set)

    # ─── Обработчики событий ────────────────────────────────────────────────────

    def _browse_wardrobe_file(self) -> None:
        """Открывает диалог выбора JSON-файла гардероба."""
        filename = filedialog.askopenfilename(
            title="Выберите JSON-файл гардероба",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if filename:
            self.wardrobe_path_var.set(filename)

    def _load_wardrobe(self) -> None:
        """
        Загружает гардероб из JSON-файла по указанному пути.

        При ошибке (файл не найден, некорректный JSON) показывает
        понятное сообщение в интерфейсе.
        """
        file_path = self.wardrobe_path_var.get().strip()

        if not file_path:
            self.wardrobe_status_var.set("Укажите путь к файлу гардероба")
            self.wardrobe_status_label.configure(foreground="red")
            return

        try:
            data = _load_json_file(file_path)
        except FileNotFoundError as e:
            self.wardrobe_status_var.set(str(e))
            self.wardrobe_status_label.configure(foreground="red")
            messagebox.showerror("Ошибка", str(e))
            return
        except json.JSONDecodeError as e:
            msg = f"Некорректный JSON в файле: {e}"
            self.wardrobe_status_var.set(msg)
            self.wardrobe_status_label.configure(foreground="red")
            messagebox.showerror("Ошибка", msg)
            return
        except PermissionError:
            msg = f"Нет прав на чтение файла: {file_path}"
            self.wardrobe_status_var.set(msg)
            self.wardrobe_status_label.configure(foreground="red")
            messagebox.showerror("Ошибка", msg)
            return
        except OSError as e:
            msg = f"Ошибка при чтении файла: {e}"
            self.wardrobe_status_var.set(msg)
            self.wardrobe_status_label.configure(foreground="red")
            messagebox.showerror("Ошибка", msg)
            return

        # Валидация структуры гардероба через ядро
        try:
            from core.recommendation_builder import validate_wardrobe_data

            validate_wardrobe_data(data)
        except InvalidWardrobeError as e:
            self.wardrobe_status_var.set(f"Некорректная структура: {e}")
            self.wardrobe_status_label.configure(foreground="red")
            messagebox.showerror("Ошибка гардероба", str(e))
            return

        self.wardrobe_data = data
        self.wardrobe_status_var.set(f"✓ Гардероб загружен: {file_path}")
        self.wardrobe_status_label.configure(foreground="green")

    def _get_dates_from_calendar(self) -> list[str]:
        """
        Собирает список дат из выбранного диапазона календаря.

        Возвращает:
            список строк с датами в формате ГГГГ-ММ-ДД
        """
        from datetime import datetime, timedelta

        start_date = self.start_date_entry.get_date()
        end_date = self.end_date_entry.get_date()

        if start_date > end_date:
            start_date, end_date = end_date, start_date

        dates: list[str] = []
        current = start_date
        while current <= end_date:
            dates.append(current.strftime("%Y-%m-%d"))
            current += timedelta(days=1)

        return dates

    def _get_recommendations(self) -> None:
        """
        Основной обработчик: собирает данные, вызывает ядро и выводит результат.

        Логика:
            1. Проверяет, загружен ли гардероб
            2. Получает список дат из календаря
            3. Вызывает get_weather_for_dates (ядро)
            4. Вызывает build_recommendations (ядро)
            5. Форматирует и выводит результат через format_recommendations (ядро)

        TODO: реализовать реальный вызов для будущих интеграций
        """
        # Проверка загрузки гардероба
        if self.wardrobe_data is None:
            messagebox.showwarning(
                "Гардероб не загружен",
                "Сначала загрузите гардероб из JSON-файла.",
            )
            return

        # Получение дат из календаря
        dates = self._get_dates_from_calendar()
        if not dates:
            messagebox.showwarning("Нет дат", "Выберите хотя бы одну дату.")
            return

        # TODO: реализовать реальный вызов внешнего API погоды
        try:
            weather_forecasts = get_weather_for_dates(dates)
        except Exception as e:
            self._show_error(f"Ошибка получения прогноза погоды: {e}")
            return

        # Заглушки внешних интеграций
        search_marketplace_item(query="шапка", category="головные уборы")
        send_vk_reminder(
            user_id="default",
            text="Ваши рекомендации по одежде готовы!",
        )

        # Формирование рекомендаций через ядро
        try:
            recommendations = build_recommendations(
                weather_forecasts=weather_forecasts,
                wardrobe=self.wardrobe_data,
                dates=dates,
            )
        except InvalidDatesError as e:
            self._show_error(str(e))
            return
        except InvalidWardrobeError as e:
            self._show_error(str(e))
            return
        except Exception as e:
            self._show_error(f"Неожиданная ошибка: {e}")
            return

        # Форматирование и вывод результата
        output = format_recommendations(recommendations)
        self._set_output(output)

    def _show_error(self, message: str) -> None:
        """Показывает сообщение об ошибке в текстовом поле."""
        self._set_output(f"ОШИБКА: {message}")

    def _set_output(self, text: str) -> None:
        """Устанавливает текст в поле вывода."""
        self.output_text.configure(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, text)
        self.output_text.configure(state=tk.DISABLED)

    def _clear_output(self) -> None:
        """Очищает текстовое поле вывода."""
        self.output_text.configure(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.configure(state=tk.DISABLED)


# ─── Точка входа ────────────────────────────────────────────────────────────────


def main() -> None:
    """Главная функция запуска GUI."""
    # Проверка наличия tkcalendar
    if Calendar is None:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Ошибка",
            "Библиотека tkcalendar не установлена.\n"
            "Установите её командой: pip install tkcalendar",
        )
        root.destroy()
        sys.exit(1)

    root = tk.Tk()
    app = WardrobeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()