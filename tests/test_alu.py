"""Проверка вычисления квадратного корня и обработки ошибок."""

import unittest
from pathlib import Path

from src.uvm.assembler import parse_program
from src.uvm.codec import encode_program
from src.uvm.machine import Machine
from src.uvm.spec import MachineError

ROOT = Path(__file__).resolve().parents[1]


class AluTests(unittest.TestCase):
    """Проверки sqrt, сохранения операнда и границ памяти."""

    def test_program(self):
        """Выполнить тестовую программу sqrt(81) с записью в память."""
        with (ROOT / "examples/sqrt.csv").open() as stream:
            binary = encode_program(parse_program(stream))
        machine = Machine()
        self.assertEqual(machine.execute(binary), 2)
        self.assertEqual(machine.memory[300], 9.)
        self.assertEqual(machine.registers[1], 81)

    def test_zero_and_fraction(self):
        """Получить корень нуля и нецелый корень двух."""
        machine = Machine()
        machine.sqrt(0, 0)
        self.assertEqual(machine.memory[0], 0.)
        machine.registers[1] = 2
        machine.sqrt(10, 1)
        self.assertAlmostEqual(machine.memory[10], 2 ** 0.5)

    def test_negative_operand(self):
        """Отклонить отрицательный операнд и сохранить ячейку."""
        machine = Machine()
        machine.registers[1] = -4
        with self.assertRaisesRegex(MachineError, "неотрицательное"):
            machine.sqrt(10, 1)
        self.assertEqual(machine.memory[10], 0)

    def test_fractional_address(self):
        """Запретить чтение по нецелому адресу из регистра."""
        machine = Machine()
        machine.registers[0] = 1.5
        with self.assertRaisesRegex(MachineError, "целым"):
            machine.read(0, 1)


if __name__ == "__main__":
    unittest.main()
