"""Чтение программ УВМ из CSV."""

import argparse
import csv
from pathlib import Path

from instruction import MAX_OPERAND, MIN_OPERAND, Instruction, Opcode


CSV_FIELDS = 2


def parse_row(row):
    """Проверить поля CSV и построить команду."""
    if len(row) != CSV_FIELDS:
        raise ValueError("ожидается строка в формате КОМАНДА,ОПЕРАНД")
    name, literal = (field.strip() for field in row)
    try:
        opcode = Opcode[name.upper()]
    except KeyError:
        raise ValueError(f"неизвестная команда {name!r}") from None
    operand = int(literal, 10)
    if not MIN_OPERAND <= operand <= MAX_OPERAND:
        raise ValueError(f"операнд вне диапазона {MIN_OPERAND}..{MAX_OPERAND}")
    return Instruction(opcode, operand)


def parse_program(path):
    """Прочитать CSV и указать номер строки при ошибке."""
    program = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        try:
            for row in reader:
                if not row or (len(row) < CSV_FIELDS and not row[0].strip()):
                    continue
                program.append(parse_row(row))
        except (ValueError, csv.Error) as error:
            raise ValueError(f"{path}:{reader.line_num}: {error}") from None
    return program


def main():
    """Запустить ассемблер из командной строки."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 14")
    parser.add_argument("source", type=Path, help="исходный CSV-файл")
    parser.add_argument("output", type=Path, help="выходной двоичный файл")
    parser.add_argument(
        "--test", action="store_true", help="показать поля A и B"
    )
    args = parser.parse_args()
    try:
        program = parse_program(args.source)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    if args.test:
        for instruction in program:
            print(f"A={instruction.opcode.value}, B={instruction.operand}")


if __name__ == "__main__":
    main()
