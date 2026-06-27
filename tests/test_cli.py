"""
Тесты для CLI-интерфейса (cli.py).

Проверяют:
- запуск с корректными файлами
- запуск с несуществующими файлами
- запуск с некорректным JSON
- запуск без аргументов
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

# Путь к cli.py относительно корня проекта
CLI_PATH = Path(__file__).resolve().parent.parent / "cli.py"

# Корректные тестовые данные
VALID_DATES = ["2026-06-01", "2026-07-01"]
VALID_WARDROBE = {
    "categories": {
        "headwear": [
            {
                "name": "Кепка",
                "temperature_range": {"min": 10, "max": 30},
                "material": "хлопок",
            }
        ],
        "outerwear": [
            {
                "name": "Ветровка",
                "temperature_range": {"min": 10, "max": 20},
                "material": "нейлон",
            }
        ],
    }
}

# Общие kwargs для subprocess.run с UTF-8 кодировкой
_SUBPROCESS_KWARGS: dict = {
    "capture_output": True,
    "text": True,
    "encoding": "utf-8",
    "errors": "replace",
}


# ─── Фикстуры для временных файлов ──────────────────────────────────────────────


@pytest.fixture
def valid_dates_file(tmp_path: Path) -> Path:
    """Создаёт временный JSON-файл с корректными датами."""
    path = tmp_path / "dates.json"
    path.write_text(json.dumps(VALID_DATES, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture
def valid_wardrobe_file(tmp_path: Path) -> Path:
    """Создаёт временный JSON-файл с корректным гардеробом."""
    path = tmp_path / "wardrobe.json"
    path.write_text(json.dumps(VALID_WARDROBE, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture
def invalid_json_file(tmp_path: Path) -> Path:
    """Создаёт временный файл с некорректным JSON."""
    path = tmp_path / "invalid.json"
    path.write_text("{это не json}", encoding="utf-8")
    return path


# ─── Тесты ──────────────────────────────────────────────────────────────────────


class TestCliValidInput:
    """Тесты запуска с корректными файлами."""

    def test_valid_files(self, valid_dates_file: Path, valid_wardrobe_file: Path) -> None:
        """Запуск с корректными JSON-файлами должен завершиться успешно (код 0)."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                str(valid_dates_file),
                "--wardrobe",
                str(valid_wardrobe_file),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 0, (
            f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}"
        )
        # В выводе должны быть заголовки рекомендаций
        assert "РЕКОМЕНДАЦИИ ПО ОДЕЖДЕ" in result.stdout
        assert "[Дата]" in result.stdout
        assert "[Одежда]" in result.stdout or "[Купить]" in result.stdout

    def test_valid_files_output_contains_dates(
        self, valid_dates_file: Path, valid_wardrobe_file: Path
    ) -> None:
        """Вывод должен содержать все запрошенные даты."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                str(valid_dates_file),
                "--wardrobe",
                str(valid_wardrobe_file),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 0
        for date_str in VALID_DATES:
            assert date_str in result.stdout


class TestCliInvalidInput:
    """Тесты запуска с некорректными аргументами."""

    def test_missing_dates_file(self, valid_wardrobe_file: Path) -> None:
        """Несуществующий файл дат -> код 1 и сообщение об ошибке."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                str(valid_wardrobe_file.parent / "nonexistent.json"),
                "--wardrobe",
                str(valid_wardrobe_file),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 1
        assert "ОШИБКА" in result.stderr.upper() or "ОШИБКА" in result.stdout.upper()

    def test_missing_wardrobe_file(self, valid_dates_file: Path) -> None:
        """Несуществующий файл гардероба -> код 1 и сообщение об ошибке."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                str(valid_dates_file),
                "--wardrobe",
                str(valid_dates_file.parent / "nonexistent.json"),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 1
        assert "ОШИБКА" in result.stderr.upper() or "ОШИБКА" in result.stdout.upper()

    def test_invalid_json_dates(self, invalid_json_file: Path, valid_wardrobe_file: Path) -> None:
        """Некорректный JSON в файле дат -> код 1."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                str(invalid_json_file),
                "--wardrobe",
                str(valid_wardrobe_file),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 1
        assert "ОШИБКА" in result.stderr.upper() or "ОШИБКА" in result.stdout.upper()

    def test_invalid_json_wardrobe(
        self, valid_dates_file: Path, invalid_json_file: Path
    ) -> None:
        """Некорректный JSON в файле гардероба -> код 1."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                str(valid_dates_file),
                "--wardrobe",
                str(invalid_json_file),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 1
        assert "ОШИБКА" in result.stderr.upper() or "ОШИБКА" in result.stdout.upper()

    def test_no_arguments(self) -> None:
        """Запуск без аргументов -> код 2 (ошибка argparse)."""
        result = subprocess.run(
            [sys.executable, str(CLI_PATH)],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 2

    def test_missing_dates_arg(self, valid_wardrobe_file: Path) -> None:
        """Запуск без --dates -> код 2."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--wardrobe",
                str(valid_wardrobe_file),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 2

    def test_missing_wardrobe_arg(self, valid_dates_file: Path) -> None:
        """Запуск без --wardrobe -> код 2."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                str(valid_dates_file),
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 2


class TestCliWithRealFiles:
    """Тесты запуска с реальными примерными файлами из проекта."""

    def test_with_example_files(self) -> None:
        """Запуск с wardrobe_example.json и dates_example.json."""
        result = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--dates",
                "dates_example.json",
                "--wardrobe",
                "wardrobe_example.json",
            ],
            **_SUBPROCESS_KWARGS,
        )
        assert result.returncode == 0, (
            f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}"
        )
        assert "РЕКОМЕНДАЦИИ ПО ОДЕЖДЕ" in result.stdout
        # Проверяем, что вывод содержит хотя бы одну дату из примера
        assert "2026-06-01" in result.stdout or "2026-06-15" in result.stdout