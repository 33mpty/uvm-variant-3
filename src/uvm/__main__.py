"""CLI ассемблера, этап 2."""

import argparse
import sys
from pathlib import Path

from .assembler import parse_program
from .codec import encode_program
from .spec import MachineError


def main():
    """Разобрать CSV, записать машинные байты и показать тестовый вывод."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 3, этап 2")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        with args.source.open(encoding="utf-8-sig", newline="") as stream:
            instructions = parse_program(stream)
        binary = encode_program(instructions)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(binary)
        print(f"Ассемблировано команд: {len(instructions)}")
        if args.test:
            print(", ".join(f"0x{byte:02X}" for byte in binary))
    except (MachineError, OSError, UnicodeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
