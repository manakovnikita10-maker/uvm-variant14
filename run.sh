#!/bin/sh
set -eu
cd "$(dirname "$0")"
python=${PYTHON:-python3}
case "${1:-}" in
    assemble) shift; exec "$python" src/assembler.py "$@" ;;
    interpret) shift; exec "$python" src/interpreter.py "$@" ;;

    test) shift; exec "$python" -m unittest discover -s tests "$@" ;;
    *) printf 'Usage: %s {assemble|interpret|test} [arguments]\n' "$0" >&2; exit 2 ;;
esac
