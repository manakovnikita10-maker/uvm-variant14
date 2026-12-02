"""Двоичное представление команд УВМ."""

from instruction import INSTRUCTION_BYTES, OPCODE_BITS, OPERAND_BITS
from instruction import Instruction, Opcode


BYTE_ORDER = "little"
OPCODE_MASK = (1 << OPCODE_BITS) - 1
MAX_WORD = (1 << (OPCODE_BITS + OPERAND_BITS)) - 1
ZERO_WORD = 0


def encode(instruction):
    """Упаковать поля A и B в двухбайтовое машинное слово."""
    word = (instruction.operand << OPCODE_BITS) | instruction.opcode
    return word.to_bytes(INSTRUCTION_BYTES, BYTE_ORDER)


def read_words(image):
    """Разбить двоичный файл на машинные слова."""
    if len(image) % INSTRUCTION_BYTES:
        raise ValueError("в конце файла осталась неполная команда")
    return [
        int.from_bytes(image[offset:offset + INSTRUCTION_BYTES], BYTE_ORDER)
        for offset in range(0, len(image), INSTRUCTION_BYTES)
    ]


def decode(word):
    """Извлечь два поля и проверить код операции и старшие биты."""
    if not ZERO_WORD <= word <= MAX_WORD:
        raise ValueError(f"недопустимое машинное слово {word}")
    opcode_value = word & OPCODE_MASK
    try:
        opcode = Opcode(opcode_value)
    except ValueError:
        raise ValueError(f"неизвестный код операции {opcode_value}") from None
    return Instruction(opcode, word >> OPCODE_BITS)
