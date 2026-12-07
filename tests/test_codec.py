"""Побайтовая проверка четырёх примеров из PDF."""

import unittest

from src.uvm.codec import encode_instruction
from src.uvm.spec import SPECS, Instruction, MachineError

CASES = (
    ("load", (34, 396), "43 c4 18 00 00 00"),
    ("read", (46, 88), "d3 85 05"),
    ("write", (53, 4, 77), "aa 06 20 34 01"),
    ("sqrt", (675, 115), "72 54 30 07"),
)


class CodecTests(unittest.TestCase):
    """Тесты little-endian и границ операндов."""

    def test_pdf_bytes(self):
        """Получить идентичные байты всех четырёх примеров."""
        for name, operands, expected in CASES:
            with self.subTest(name=name):
                self.assertEqual(
                    encode_instruction(Instruction(name, operands)),
                    bytes.fromhex(expected),
                )

    def test_field_boundaries(self):
        """Принять максимальное значение каждого поля, отклонить следующее."""
        for name, spec in SPECS.items():
            values = [(1 << field.width) - 1 for field in spec.fields]
            self.assertEqual(
                len(encode_instruction(Instruction(name, tuple(values)))),
                spec.size,
            )
            for index in range(len(values)):
                invalid = values.copy()
                invalid[index] += 1
                with self.subTest(name=name, field=index):
                    with self.assertRaises(MachineError):
                        encode_instruction(Instruction(name, tuple(invalid)))

    def test_invalid_instruction_objects(self):
        """Отклонить неизвестный opcode, число полей и неверные значения."""
        cases = (
            Instruction("bad", ()), Instruction("load", ()),
            Instruction("load", (-1, 0)), Instruction("load", (1.5, 0)),
        )
        for instruction in cases:
            with self.subTest(instruction=instruction):
                with self.assertRaises(MachineError):
                    encode_instruction(instruction)


if __name__ == "__main__":
    unittest.main()
