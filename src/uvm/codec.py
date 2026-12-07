"""Упаковка инструкций в машинные байты варианта 3."""

from .spec import BYTE_ORDER, SPECS, ZERO, MachineError


def encode_instruction(instruction):
    """Сформировать little-endian байты с проверкой каждого поля."""
    if instruction.name not in SPECS:
        raise MachineError(f"Неизвестная команда {instruction.name!r}.")
    spec = SPECS[instruction.name]
    if len(instruction.operands) != len(spec.fields):
        raise MachineError("Неверное число операндов.")
    word = spec.opcode
    for field, value in zip(spec.fields, instruction.operands):
        if type(value) is not int:
            raise MachineError(f"Поле {field.name} должно быть целым.")
        if value < ZERO or value.bit_length() > field.width:
            raise MachineError(f"Поле {field.name} не помещается в команду.")
        word |= value << field.shift
    return word.to_bytes(spec.size, BYTE_ORDER)


def encode_program(instructions):
    """Соединить машинные представления команд в один бинарный блок."""
    return b"".join(encode_instruction(item) for item in instructions)
