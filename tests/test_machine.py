"""Проверка исполнения и разделения памяти."""

import io
import unittest
from pathlib import Path

from src.uvm.assembler import parse_program
from src.uvm.codec import decode_program, encode_program
from src.uvm.dump import parse_range
from src.uvm.machine import Machine
from src.uvm.spec import MachineError

ROOT = Path(__file__).resolve().parents[1]


class MachineTests(unittest.TestCase):
    """Тесты адресации, копирования и ошибочного бинарного ввода."""

    def test_copy_array(self):
        """Скопировать массив и сохранить исходные ячейки."""
        with (ROOT / "examples/copy.csv").open() as stream:
            binary = encode_program(parse_program(stream))
        machine = Machine()
        machine.execute(binary)
        expected = [4, 9, 16, 25, 36]
        self.assertEqual(machine.memory[100:105], expected)
        self.assertEqual(machine.memory[200:205], expected)
        self.assertEqual(machine.memory[105:200], [0] * 95)

    def test_decode_round_trip(self):
        """Декодировать все четыре эталонные инструкции."""
        with (ROOT / "examples/spec.csv").open() as stream:
            program = parse_program(stream)
        self.assertEqual(list(decode_program(encode_program(program))), program)

    def test_invalid_binary(self):
        """Отклонить неизвестный opcode, обрыв и биты заполнения."""
        for binary in (b"\x00", b"\x03", bytes.fromhex("03 00 00 00 00 80")):
            with self.subTest(binary=binary):
                with self.assertRaises(MachineError):
                    Machine().execute(binary)

    def test_out_of_bounds_address(self):
        """Отклонить адрес за пределами массива данных."""
        source = "command,b,c,d\nload,0,65536,\nread,0,1,\n"
        binary = encode_program(parse_program(io.StringIO(source)))
        with self.assertRaisesRegex(MachineError, "вне памяти"):
            Machine().execute(binary)

    def test_ranges(self):
        """Проверить включительные границы дампа и ошибки диапазона."""
        self.assertEqual(parse_range("0:65535"), (0, 65535))
        for value in ("-1:4", "2:1", "0:65536", "x:1", "0", "0:1:2"):
            with self.subTest(value=value):
                with self.assertRaises(MachineError):
                    parse_range(value)


if __name__ == "__main__":
    unittest.main()
