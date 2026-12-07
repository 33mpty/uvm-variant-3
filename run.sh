#!/bin/sh
set -eu
cd "$(dirname "$0")"
python_bin="${PYTHON:-python3}"
case "${1:-}" in
    test) exec "$python_bin" -m unittest discover -s tests -v ;;
    check) exec "$python_bin" -m scripts.check_style ;;
    demo)
        mkdir -p out
        exec "$python_bin" -m src.uvm examples/spec.csv out/spec.bin --test ;;
esac
exec "$python_bin" -X utf8 -m src.uvm "$@"
