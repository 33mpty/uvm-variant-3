"""Проверка ограничений оформления из методички средствами AST."""

import ast
import io
import re
import subprocess
import tokenize
from pathlib import Path

MAX_WIDTH = 80
MAX_FILE_LINES = 1000
MAX_FUNCTION_LINES = 40
MAX_ARGUMENTS = 7
MAX_COMPLEXITY = 10
SNAKE_CASE = re.compile(r"_?[a-z][a-z0-9_]*|__[a-z]+__")
BRANCHES = (
    ast.If, ast.IfExp, ast.For, ast.While, ast.ExceptHandler, ast.Assert
)
REQUIRED = ("README.md", ".gitignore", "src", "tests", "run.sh")
FORBIDDEN = {".idea", ".vscode", "__pycache__", ".venv", "out"}
BINARY_SUFFIXES = {".zip", ".bin", ".pyc", ".png", ".pdf", ".exe"}
ROOT = Path(__file__).resolve().parents[1]


def complexity(node):
    """Посчитать ветвления, логические условия и включения функции."""
    result = 1
    for part in ast.walk(node):
        if isinstance(part, BRANCHES):
            result += 1
        elif isinstance(part, ast.BoolOp):
            result += len(part.values) - 1
        elif isinstance(part, ast.comprehension):
            result += 1 + len(part.ifs)
    return result


def check_function(node):
    """Проверить длину, сложность, число аргументов и docstring."""
    arguments = node.args
    total = len(arguments.posonlyargs + arguments.args + arguments.kwonlyargs)
    total += bool(arguments.vararg) + bool(arguments.kwarg)
    checks = {
        "длина функции": node.end_lineno - node.lineno + 1
        <= MAX_FUNCTION_LINES,
        "аргументы": total <= MAX_ARGUMENTS,
        "сложность": complexity(node) <= MAX_COMPLEXITY,
        "docstring": bool(ast.get_docstring(node)),
        "имя функции": bool(SNAKE_CASE.fullmatch(node.name)),
    }
    return [name for name, valid in checks.items() if not valid]


def check_node(node):
    """Найти числовые литералы в сравнениях и неверные псевдонимы."""
    problems = []
    if isinstance(node, ast.Compare):
        for value in [node.left, *node.comparators]:
            if isinstance(value, ast.Constant):
                if type(value.value) in (int, float):
                    problems.append("числовой литерал в сравнении")
    if isinstance(node, ast.alias) and node.asname:
        if not SNAKE_CASE.fullmatch(node.asname):
            problems.append("имя псевдонима")
    return problems


def inspect_python(path):
    """Проверить один Python-файл без исполнения его содержимого."""
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    problems = []
    if len(lines) > MAX_FILE_LINES:
        problems.append(f"{path}: слишком большой файл")
    for number, line in enumerate(lines, start=1):
        if len(line) > MAX_WIDTH:
            problems.append(f"{path}:{number}: длина строки {len(line)}")
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    for token in tokens:
        if token.type == tokenize.COMMENT:
            problems.append(f"{path}:{token.start[0]}: комментарий")
    for node in ast.walk(ast.parse(source)):
        issues = check_node(node)
        if isinstance(node, ast.FunctionDef):
            issues += check_function(node)
        for issue in issues:
            problems.append(f"{path}:{node.lineno}: {issue}")
    return problems


def tracked_files():
    """Получить список файлов, которые действительно входят в Git."""
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT,
        check=True, capture_output=True,
    )
    return [Path(name) for name in result.stdout.decode().split("\0") if name]


def main():
    """Проверить структуру и исходники и вывести результат."""
    problems = [
        f"Отсутствует {name}" for name in REQUIRED
        if not (ROOT / name).exists()
    ]
    for relative in tracked_files():
        path = ROOT / relative
        if FORBIDDEN.intersection(relative.parts):
            problems.append(f"Служебный файл в Git: {relative}")
        if relative.suffix in BINARY_SUFFIXES:
            problems.append(f"Сгенерированный файл в Git: {relative}")
        if relative.suffix == ".py":
            problems.extend(inspect_python(path))
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print("Проверка структуры и Python-кода пройдена.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
