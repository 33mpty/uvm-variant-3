"""Точка входа ассемблера и интерпретатора УВМ."""

import sys

from .cli import assemble, parse_arguments, run
from .spec import MachineError


def main():
    """Запустить выбранную команду и показать ожидаемые ошибки."""
    args = parse_arguments()
    try:
        actions = {"assemble": assemble, "run": run}
        actions[args.command](args)
    except (MachineError, OSError, UnicodeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
