"""Дамп памяти УВМ в формате XML."""

import xml.etree.ElementTree as xml

from instruction import MAX_OPERAND, MIN_OPERAND


def validate_range(start, end):
    """Проверить включительные границы адресов."""
    if not MIN_OPERAND <= start <= end <= MAX_OPERAND:
        raise ValueError(
            f"нужен диапазон адресов {MIN_OPERAND} <= начало "
            f"<= конец <= {MAX_OPERAND}"
        )


def write_dump(path, memory, start, end):
    """Сохранить диапазон памяти, включая обе границы."""
    validate_range(start, end)
    root = xml.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = xml.SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    xml.indent(root, space="  ")
    xml.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
