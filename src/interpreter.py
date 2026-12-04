"""Интерпретатор двоичных программ УВМ."""

import argparse
from pathlib import Path
from xml.etree.ElementTree import ParseError

from instruction import MAX_OPERAND, Opcode
from machine_code import decode, read_words
from memory_xml import read_initial_values, validate_range, write_dump


MEMORY_SIZE = MAX_OPERAND + 1
INITIAL_VALUE = 0


class Machine:
    """Единая память команд и данных и регистр-аккумулятор."""

    def __init__(self, words):
        """Разместить программу в начале общей памяти."""
        if len(words) > MEMORY_SIZE:
            raise ValueError(f"в памяти доступно {MEMORY_SIZE} ячеек")
        self.memory = [INITIAL_VALUE] * MEMORY_SIZE
        self.memory[:len(words)] = words
        self.program_size = len(words)
        self.accumulator = INITIAL_VALUE

    def execute(self, instruction):
        """Выполнить команду с кодом A и операндом B."""
        opcode = instruction.opcode
        operand = instruction.operand
        if opcode == Opcode.LOAD:
            self.accumulator = operand
        elif opcode == Opcode.READ:
            self.accumulator = self.memory[operand]
        elif opcode == Opcode.WRITE:
            self.memory[operand] = self.accumulator
        elif opcode == Opcode.ABS:
            source = self.accumulator
            validate_range(source, source)
            self.memory[operand] = abs(self.memory[source])

    def run(self):
        """Последовательно читать слова из памяти и выполнять команды."""
        for address in range(self.program_size):
            try:
                self.execute(decode(self.memory[address]))
            except ValueError as error:
                message = f"команда по адресу {address}: {error}"
                raise ValueError(message) from None


def main():
    """Выполнить программу, затем сохранить дамп памяти."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ, вариант 14"
    )
    parser.add_argument("program", type=Path, help="двоичная программа")
    parser.add_argument("dump", type=Path, help="выходной дамп XML")
    parser.add_argument("start", type=int, help="первый адрес дампа")
    parser.add_argument("end", type=int, help="последний адрес дампа")
    parser.add_argument("--init", type=Path, help="начальные данные XML")
    args = parser.parse_args()
    try:
        validate_range(args.start, args.end)
        machine = Machine(read_words(args.program.read_bytes()))
        if args.init is not None:
            values = read_initial_values(args.init, machine.program_size)
            for address, value in values.items():
                machine.memory[address] = value
        machine.run()
        write_dump(args.dump, machine.memory, args.start, args.end)
    except (ValueError, OSError, ParseError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
