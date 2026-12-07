#!/bin/sh
set -eu
cd "$(dirname "$0")"
python_bin="${PYTHON:-python3}"
case "${1:-}" in
    test) exec "$python_bin" -m unittest discover -s tests -v ;;
    check) exec "$python_bin" -m scripts.check_style ;;
    demo)
        mkdir -p out
        "$python_bin" -m src.uvm assemble examples/copy.csv out/copy.bin
        "$python_bin" -m src.uvm run out/copy.bin out/copy.csv --range 100:204
        exec "$python_bin" -c 'from pathlib import Path; print(Path("out/copy.csv").read_text())' ;;
esac
exec "$python_bin" -X utf8 -m src.uvm "$@"
