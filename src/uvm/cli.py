"""Команды сборки CSV и выполнения бинарной программы."""

import argparse
from pathlib import Path

from .assembler import parse_program
from .codec import encode_program
from .dump import parse_range, write_dump
from .machine import Machine


def parse_arguments():
    """Разобрать параметры ассемблера или интерпретатора."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 3")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="Собрать CSV")
    assembler.add_argument("source", type=Path)
    assembler.add_argument("output", type=Path)
    assembler.add_argument("--test", action="store_true")
    runner = commands.add_parser("run", help="Выполнить бинарный файл")
    runner.add_argument("binary", type=Path)
    runner.add_argument("dump", type=Path)
    runner.add_argument("--range", required=True, dest="memory_range")
    return parser.parse_args()


def assemble(args):
    """Собрать CSV в машинный код и вывести число команд."""
    with args.source.open(encoding="utf-8-sig", newline="") as stream:
        instructions = parse_program(stream)
    binary = encode_program(instructions)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(binary)
    print(f"Ассемблировано команд: {len(instructions)}")
    if args.test:
        print(", ".join(f"0x{byte:02X}" for byte in binary))


def run(args):
    """Исполнить файл и сохранить CSV-дамп после успешного выполнения."""
    limits = parse_range(args.memory_range)
    binary = args.binary.read_bytes()
    machine = Machine()
    count = machine.execute(binary)
    write_dump(args.dump, machine.memory, limits)
    print(f"Выполнено команд: {count}. Дамп: {args.dump}")
