"""Проверка CSV и промежуточных полей из спецификации."""

import io
import unittest
from pathlib import Path

from src.uvm.assembler import parse_program
from src.uvm.spec import MachineError

ROOT = Path(__file__).resolve().parents[1]


class AssemblerTests(unittest.TestCase):
    """Тесты четырёх инструкций и некорректного исходного текста."""

    def test_spec_fields(self):
        """Воспроизвести A/B/C/D четырёх примеров PDF."""
        with (ROOT / "examples/spec.csv").open() as stream:
            instructions = parse_program(stream)
        self.assertEqual([item.fields() for item in instructions], [
            {"A": 3, "B": 34, "C": 396},
            {"A": 19, "B": 46, "C": 88},
            {"A": 10, "B": 53, "C": 4, "D": 77},
            {"A": 18, "B": 675, "C": 115},
        ])

    def test_bad_rows(self):
        """Отклонить неизвестные команды и некорректные поля."""
        rows = (
            "unknown,0,0,", "load,128,0,", "load,0,536870912,",
            "load,-1,0,", "load,0,1,7", "write,16384,0,0",
            "sqrt,32768,0,", "read,0,128,", "read,x,0,", "read,0,",
        )
        for row in rows:
            with self.subTest(row=row):
                with self.assertRaises(MachineError):
                    parse_program(io.StringIO("command,b,c,d\n" + row))

    def test_empty_and_malformed_csv(self):
        """Проверить пустую программу и повреждённый CSV."""
        self.assertEqual(parse_program(io.StringIO("command,b,c,d\n")), [])
        for source in ("", "bad,header\n", 'command,b,c,d\n"unclosed'):
            with self.subTest(source=source):
                with self.assertRaises(MachineError):
                    parse_program(io.StringIO(source))


if __name__ == "__main__":
    unittest.main()
