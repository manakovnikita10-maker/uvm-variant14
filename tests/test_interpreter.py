"""Проверки интерпретатора через бинарную программу и XML-дамп."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml


ROOT = Path(__file__).resolve().parents[1]
ASSEMBLER = ROOT / "src" / "assembler.py"
INTERPRETER = ROOT / "src" / "interpreter.py"
EXAMPLES = ROOT / "examples"
PYTHON = [sys.executable, "-X", "utf8"]


def run_example(name, start, end, extra=()):
    """Ассемблировать пример и вернуть адреса и значения из дампа."""
    with tempfile.TemporaryDirectory() as directory:
        binary = Path(directory) / "program.bin"
        dump = Path(directory) / "memory.xml"
        source = EXAMPLES / f"{name}.csv"
        subprocess.run(
            [*PYTHON, ASSEMBLER, source, binary],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            [*PYTHON, INTERPRETER, binary, dump, str(start), str(end), *extra],
            check=True,
            capture_output=True,
        )
        return {
            int(cell.attrib["address"]): int(cell.text)
            for cell in xml.parse(dump).getroot()
        }


class InterpreterTest(unittest.TestCase):
    """Проверить результат работы с общей памятью УВМ."""

    def test_copy_array(self):
        """Копирование сохраняет элементы источника и назначения."""
        source = run_example("copy", 100, 102)
        destination = run_example("copy", 200, 202)
        self.assertEqual(source, {100: 12, 101: 34, 102: 56})
        self.assertEqual(destination, {200: 12, 201: 34, 202: 56})

    def test_program_in_shared_memory(self):
        """Дамп первых ячеек содержит реальные машинные слова."""
        self.assertEqual(run_example("copy", 0, 1), {0: 96, 1: 802})

    def test_write_changes_next_instruction(self):
        """Запись в адрес команды меняет результат её выполнения."""
        source = "LOAD,56\nWRITE,2\nLOAD,1\nWRITE,100\n"
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            program = directory / "program.csv"
            binary = directory / "program.bin"
            dump = directory / "memory.xml"
            program.write_text(source, encoding="utf-8")
            subprocess.run(
                [*PYTHON, ASSEMBLER, program, binary],
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [*PYTHON, INTERPRETER, binary, dump, "100", "100"],
                check=True,
            )
            self.assertEqual(xml.parse(dump).getroot().findtext("cell"), "7")

    def test_abs_uses_indirect_address(self):
        """ABS берёт данные из памяти по адресу в аккумуляторе."""
        options = ("--init", EXAMPLES / "abs-input.xml")
        source = run_example("abs", 100, 102, options)
        result = run_example("abs", 200, 202, options)
        self.assertEqual(source, {100: -25, 101: 0, 102: 19})
        self.assertEqual(result, {200: 25, 201: 0, 202: 19})

    def test_abs_vectors(self):
        """Сверить шесть результатов и исходные данные для трёх примеров."""
        cases = [
            ("vector-1", 100, 200, [-9, 0, 7, -15, 2, -1]),
            ("vector-2", 300, 400, [-512, -1, -128, -7, -255, -1024]),
            ("vector-3", 900, 1018, [183, 0, 1024, 65, 0, 4096]),
        ]
        for name, start, destination, values in cases:
            with self.subTest(program=name):
                options = ("--init", EXAMPLES / f"{name}-input.xml")
                end = destination + len(values) - 1
                result = run_example(name, start, end, options)
                source = [result[start + i] for i in range(len(values))]
                target = [result[destination + i] for i in range(len(values))]
                self.assertEqual(source, values)
                self.assertEqual(target, list(map(abs, values)))
