"""Форматы четырёх команд УВМ варианта 3."""

from dataclasses import dataclass

OPCODE_BITS = 5
OPCODE_MASK = (1 << OPCODE_BITS) - 1
REGISTER_COUNT = 128
MEMORY_SIZE = 65536
BYTE_ORDER = "little"
ZERO = 0


class MachineError(Exception):
    """Ошибка ассемблирования, декодирования или выполнения УВМ."""


@dataclass(frozen=True)
class Field:
    """Имя, начальный бит и ширина беззнакового поля команды."""

    name: str
    shift: int
    width: int


@dataclass(frozen=True)
class InstructionSpec:
    """Код операции, размер команды в байтах и её операндные поля."""

    opcode: int
    size: int
    fields: tuple


SPECS = {
    "load": InstructionSpec(
        3, 6, (Field("B", 5, 7), Field("C", 12, 29))
    ),
    "read": InstructionSpec(
        19, 3, (Field("B", 5, 7), Field("C", 12, 7))
    ),
    "write": InstructionSpec(
        10, 5, (Field("B", 5, 14), Field("C", 19, 7), Field("D", 26, 7))
    ),
    "sqrt": InstructionSpec(
        18, 4, (Field("B", 5, 15), Field("C", 20, 7))
    ),
}
BY_OPCODE = {spec.opcode: name for name, spec in SPECS.items()}
CSV_HEADER = ["command", "b", "c", "d"]


@dataclass(frozen=True)
class Instruction:
    """Проверенная команда с операндами в порядке полей спецификации."""

    name: str
    operands: tuple

    def fields(self):
        """Вернуть A и операндные поля для вывода тестового режима."""
        spec = SPECS[self.name]
        result = {"A": spec.opcode}
        result.update(
            (field.name, value)
            for field, value in zip(spec.fields, self.operands)
        )
        return result
