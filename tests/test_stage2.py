import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.asm import (
    assemble,
    encode_instruction,
    encode_program,
    format_code,
)
from src.assembler import main

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "programs" / "spec_tests.asm"
SPEC_BYTES = (
    "0x2E, 0x96, 0x00, 0x00, 0x00\n"
    "0xBC, 0xE4, 0x01, 0x00\n"
    "0xCE, 0x50\n"
    "0x8F, 0x8E, 0x01, 0x00\n"
)
SPEC_CODE = bytes((
    0x2E, 0x96, 0x00, 0x00, 0x00,
    0xBC, 0xE4, 0x01, 0x00,
    0xCE, 0x50,
    0x8F, 0x8E, 0x01, 0x00,
))

class TestStage2Code(unittest.TestCase):

    def test_each_instruction(self) -> None:
        cases = {
            "ldc 300": bytes((0x2E, 0x96, 0x00, 0x00, 0x00)),
            "ldm 969": bytes((0xBC, 0xE4, 0x01, 0x00)),
            "stm 161": bytes((0xCE, 0x50)),
            "not 797": bytes((0x8F, 0x8E, 0x01, 0x00)),
        }
        for line, expected in cases.items():
            item = assemble(line)[0]
            self.assertEqual(encode_instruction(item), expected)

    def test_spec_program(self) -> None:
        text = SPEC.read_text(encoding="utf-8")
        program = assemble(text)
        self.assertEqual(encode_program(program), SPEC_CODE)
        self.assertEqual(format_code(program), SPEC_BYTES)
        self.assertEqual(len(SPEC_CODE), 15)

    def test_sizes(self) -> None:
        sizes = {
            "ldc 0": 5,
            "ldm 0": 4,
            "stm 0": 2,
            "not 0": 4,
        }
        for line, size in sizes.items():
            item = assemble(line)[0]
            self.assertEqual(len(encode_instruction(item)), size)

class TestStage2Cli(unittest.TestCase):

    def test_test_mode_writes_and_prints(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "spec.bin"
            buf = io.StringIO()
            with redirect_stdout(buf):
                _run(str(path), "on")
            self.assertEqual(path.read_bytes(), SPEC_CODE)
            text = buf.getvalue()
            self.assertIn(SPEC_BYTES, text)
            self.assertIn("Размер двоичного файла: 15 байт", text)

    def test_plain_mode_prints_size_only(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "spec.bin"
            buf = io.StringIO()
            with redirect_stdout(buf):
                _run(str(path), "off")
            self.assertEqual(path.read_bytes(), SPEC_CODE)
            text = buf.getvalue()
            self.assertNotIn("0x2E", text)
            size = "Размер двоичного файла: 15 байт\n"
            self.assertEqual(text, size)

def _run(output: str, mode: str) -> None:
    import sys

    old = sys.argv
    sys.argv = [
        "assembler",
        "--source",
        str(SPEC),
        "--output",
        output,
        "--test-mode",
        mode,
    ]
    try:
        main()
    finally:
        sys.argv = old

if __name__ == "__main__":
    unittest.main()
