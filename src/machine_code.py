"""Двоичное представление команд УВМ."""

from instruction import INSTRUCTION_BYTES, OPCODE_BITS


BYTE_ORDER = "little"


def encode(instruction):
    """Упаковать поля A и B в двухбайтовое машинное слово."""
    word = (instruction.operand << OPCODE_BITS) | instruction.opcode
    return word.to_bytes(INSTRUCTION_BYTES, BYTE_ORDER)
