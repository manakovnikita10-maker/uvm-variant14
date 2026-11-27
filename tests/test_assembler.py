"""Сверка CSV со всеми тестовыми командами спецификации."""

from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC_CSV = ROOT / "examples" / "spec.csv"
ASSEMBLER = ROOT / "src" / "assembler.py"


class AssemblerTest(unittest.TestCase):
    """Проверки через обычный интерфейс командной строки."""

    def test_specification_fields(self):
        """Все четыре образца должны совпадать с полями в сборнике."""
        result = subprocess.run(
            [
                sys.executable,
                str(ASSEMBLER),
                str(SPEC_CSV),
                "out.bin",
                "--test",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.stdout.splitlines(),
            ["A=0, B=373", "A=6, B=151", "A=2, B=502", "A=5, B=57"],
        )
