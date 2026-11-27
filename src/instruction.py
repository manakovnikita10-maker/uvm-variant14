"""Поля команды и коды операций УВМ варианта 14."""

from dataclasses import dataclass
from enum import IntEnum


OPCODE_BITS = 3
OPERAND_BITS = 10
MIN_OPERAND = 0
MAX_OPERAND = (1 << OPERAND_BITS) - 1
INSTRUCTION_BYTES = 2


class Opcode(IntEnum):
    """Мнемоники CSV и значения поля A."""

    LOAD = 0
    WRITE = 2
    ABS = 5
    READ = 6


@dataclass(frozen=True)
class Instruction:
    """Команда в форме полей A (код) и B (операнд)."""

    opcode: Opcode
    operand: int
