"""Сверка CSV со всеми тестовыми командами спецификации."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC_CSV = ROOT / "examples" / "spec.csv"
ASSEMBLER = ROOT / "src" / "assembler.py"


class AssemblerTest(unittest.TestCase):
    """Проверки через обычный интерфейс командной строки."""

    def test_specification_bytes(self):
        """Проверить эталонные байты в файле и в терминале."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "spec.bin"
            args = [sys.executable, "-X", "utf8", ASSEMBLER, SPEC_CSV, output]
            args.append("--test")
            result = subprocess.run(
                args, check=True, capture_output=True, encoding="utf-8"
            )
            expected = bytes.fromhex("A8 0B BE 04 B2 0F CD 01")
            self.assertEqual(output.read_bytes(), expected)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "0xA8, 0x0B",
                "0xBE, 0x04",
                "0xB2, 0x0F",
                "0xCD, 0x01",
                "Размер двоичного файла: 8 байт",
            ],
        )
