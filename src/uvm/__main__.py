"""CLI ассемблера, этап 1."""

import argparse
import sys
from pathlib import Path

from .assembler import parse_program
from .spec import MachineError


def main():
    """Разобрать CSV и показать промежуточные поля в тестовом режиме."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 3, этап 1")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        with args.source.open(encoding="utf-8-sig", newline="") as stream:
            instructions = parse_program(stream)
        if args.test:
            for instruction in instructions:
                print(", ".join(
                    f"{key}={value}"
                    for key, value in instruction.fields().items()
                ))
        print(f"Разобрано команд: {len(instructions)}")
    except (MachineError, OSError, UnicodeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
