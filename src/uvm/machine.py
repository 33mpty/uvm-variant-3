"""Раздельная память команд, регистров и данных учебной машины."""

import math

from .codec import decode_program
from .spec import MEMORY_SIZE, REGISTER_COUNT, ZERO, MachineError


def memory_address(value):
    """Проверить тип и границы адреса в массиве данных."""
    if type(value) is not int:
        raise MachineError(f"Адрес памяти должен быть целым: {value!r}.")
    if value < ZERO or value >= MEMORY_SIZE:
        raise MachineError(f"Адрес вне памяти: {value}.")
    return value


class Machine:
    """Исполнить прямолинейную программу с отдельными регистрами и памятью."""

    def __init__(self):
        """Создать обнулённые регистры и массив данных."""
        self.registers = [0] * REGISTER_COUNT
        self.memory = [0] * MEMORY_SIZE

    def load(self, target, value):
        """Загрузить константу в регистр B."""
        self.registers[target] = value

    def read(self, pointer, target):
        """Скопировать ячейку по адресу из R[B] в регистр C."""
        address = memory_address(self.registers[pointer])
        self.registers[target] = self.memory[address]

    def write(self, offset, source, base):
        """Записать R[C] по адресу R[D]+B."""
        address = memory_address(self.registers[base] + offset)
        self.memory[address] = self.registers[source]

    def sqrt(self, address, source):
        """Записать квадратный корень R[C] в ячейку памяти B."""
        address = memory_address(address)
        value = self.registers[source]
        if value < ZERO:
            raise MachineError("sqrt требует неотрицательное значение.")
        self.memory[address] = math.sqrt(value)

    def execute(self, binary):
        """Декодировать команды по порядку и выполнить операции УВМ."""
        operations = {
            "load": self.load, "read": self.read, "write": self.write,
            "sqrt": self.sqrt,
        }
        count = 0
        for instruction in decode_program(binary):
            operation = operations.get(instruction.name)
            if operation is None:
                raise MachineError("Операция не реализована.")
            operation(*instruction.operands)
            count += 1
        return count
