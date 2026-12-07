"""Разбор диапазона и сохранение памяти в CSV."""

import csv

from .machine import memory_address
from .spec import MachineError

RANGE_PARTS = 2


def parse_range(value):
    """Разобрать включительный диапазон start:end внутри памяти."""
    parts = value.split(":")
    if len(parts) != RANGE_PARTS:
        raise MachineError("Диапазон должен иметь формат start:end.")
    try:
        start, end = map(int, parts)
    except ValueError as exc:
        raise MachineError("Адреса диапазона должны быть целыми.") from exc
    memory_address(start)
    memory_address(end)
    if start > end:
        raise MachineError("Начало диапазона больше конца.")
    return start, end


def write_dump(path, memory, limits):
    """Записать все ячейки заданного включительного диапазона в CSV."""
    start, end = limits
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["address", "value"])
        writer.writerows(
            (address, memory[address]) for address in range(start, end + 1)
        )
