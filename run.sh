#!/bin/sh
set -eu
cd "$(dirname "$0")"
python_bin="${PYTHON:-python3}"
case "${1:-}" in
    test) exec "$python_bin" -m unittest discover -s tests -v ;;
    check) exec "$python_bin" -m scripts.check_style ;;
    demo)
        mkdir -p out
        for name in squares mixed zeros; do
            "$python_bin" -m src.uvm assemble \
                "examples/vector-$name.csv" "out/$name.bin"
            "$python_bin" -m src.uvm run \
                "out/$name.bin" "out/$name.csv" --range 100:104
            cat "out/$name.csv"
        done
        exit 0 ;;
esac
exec "$python_bin" -X utf8 -m src.uvm "$@"
