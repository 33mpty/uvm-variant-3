"""Сборка и исполнение программ через пользовательский CLI."""

import csv
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cli(*arguments):
    """Запустить обычную точку входа УВМ отдельным процессом."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "src.uvm", *map(str, arguments)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )


class CliTests(unittest.TestCase):
    """Проверки трёх векторов и пользовательской диагностики."""

    def check_vector(self, name, values, directory):
        """Собрать программу и проверить все пять ячеек CSV-дампа."""
        binary = directory / f"{name}.bin"
        dump = directory / f"{name}.csv"
        source = ROOT / "examples" / f"vector-{name}.csv"
        assembled = cli("assemble", source, binary, "--test")
        self.assertEqual(assembled.returncode, 0, assembled.stderr)
        self.assertIn("Ассемблировано команд: 26", assembled.stdout)
        result = cli("run", binary, dump, "--range", "100:104")
        self.assertEqual(result.returncode, 0, result.stderr)
        with dump.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([int(row["address"]) for row in rows],
                         list(range(100, 105)))
        for row, value in zip(rows, values):
            self.assertAlmostEqual(float(row["value"]), math.sqrt(value))

    def test_three_vectors(self):
        """Заменить исходные векторы длины 5 квадратными корнями."""
        cases = {
            "squares": [1, 4, 9, 16, 25],
            "mixed": [0, 2, 3, 10, 100],
            "zeros": [0, 0, 0, 0, 0],
        }
        with tempfile.TemporaryDirectory() as directory:
            for name, values in cases.items():
                with self.subTest(name=name):
                    self.check_vector(name, values, Path(directory))

    def test_error_does_not_create_dump(self):
        """Не создавать дамп при неизвестном opcode."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "bad.bin"
            dump = Path(directory) / "dump.csv"
            binary.write_bytes(b"\x00")
            result = cli("run", binary, dump, "--range", "0:4")
            self.assertEqual(result.returncode, 2)
            self.assertIn("opcode", result.stderr)
            self.assertFalse(dump.exists())

    def test_missing_input(self):
        """Сообщить об отсутствующем файле без трассировки Python."""
        result = cli("assemble", ROOT / "absent.csv", "out/absent.bin")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Ошибка:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
