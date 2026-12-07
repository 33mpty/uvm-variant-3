"""Чтение человекочитаемого CSV в промежуточное представление УВМ."""

import csv

from .spec import CSV_HEADER, SPECS, ZERO, Instruction, MachineError


def parse_operands(name, cells):
    """Прочитать только поля команды и проверить их битовые границы."""
    spec = SPECS[name]
    count = len(spec.fields)
    if any(cells[count:]):
        raise MachineError(f"{name}: лишнее поле операнда.")
    values = []
    for field, cell in zip(spec.fields, cells):
        try:
            value = int(cell, 10)
        except ValueError as exc:
            raise MachineError(f"{name}: поле {field.name} не целое.") from exc
        if value < ZERO or value.bit_length() > field.width:
            raise MachineError(
                f"{name}: поле {field.name} вне диапазона "
                f"0..{(1 << field.width) - 1}."
            )
        values.append(value)
    return tuple(values)


def parse_row(row):
    """Проверить столбцы одной строки и построить команду."""
    if len(row) != len(CSV_HEADER):
        raise MachineError("Нужны четыре столбца command,b,c,d.")
    name, *cells = (cell.strip() for cell in row)
    if name not in SPECS:
        raise MachineError(f"Неизвестная команда {name!r}.")
    return Instruction(name, parse_operands(name, cells))


def parse_program(source):
    """Разобрать CSV-поток и добавить номера строк к диагностике."""
    reader = csv.reader(source, strict=True)
    try:
        if next(reader, None) != CSV_HEADER:
            raise MachineError("Заголовок должен быть command,b,c,d.")
        instructions = []
        for row in reader:
            if row:
                instructions.append(parse_row(row))
        return instructions
    except (csv.Error, MachineError) as exc:
        raise MachineError(f"Строка {reader.line_num}: {exc}") from exc
