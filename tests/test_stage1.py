import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.asm import AsmError, assemble, format_program
from src.assembler import main
from src.config import ConfigError, parse_args, validate_config

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "programs" / "spec_tests.asm"
SPEC_TEXT = (
    "A=46, B=300\n"
    "A=60, B=969\n"
    "A=78, B=161\n"
    "A=15, B=797\n"
)

class TestStage1Language(unittest.TestCase):

    def test_spec_fields(self) -> None:
        text = SPEC.read_text(encoding="utf-8")
        program = assemble(text)
        self.assertEqual(format_program(program), SPEC_TEXT)

    def test_each_command(self) -> None:
        cases = {
            "ldc 300": {"A": 46, "B": 300},
            "ldm 969": {"A": 60, "B": 969},
            "stm 161": {"A": 78, "B": 161},
            "not 797": {"A": 15, "B": 797},
        }
        for line, expected in cases.items():
            self.assertEqual(assemble(line), [expected])

    def test_hex_and_case(self) -> None:
        text = "LDC 0x12C ; константа 300\n"
        self.assertEqual(assemble(text), [{"A": 46, "B": 300}])

    def test_comment_and_blank(self) -> None:
        text = "; только комментарий\n\nldc 1\n"
        self.assertEqual(assemble(text), [{"A": 46, "B": 1}])

    def test_ranges(self) -> None:
        self.assertEqual(assemble("stm 255")[0]["B"], 255)
        self.assertEqual(assemble("ldm 16777215")[0]["B"], 16777215)
        with self.assertRaises(AsmError):
            assemble("stm 256")
        with self.assertRaises(AsmError):
            assemble("ldc 134217728")

class TestStage1Errors(unittest.TestCase):

    def test_unknown_command(self) -> None:
        with self.assertRaises(AsmError) as ctx:
            assemble("add 1")
        self.assertIn("неизвестная команда", str(ctx.exception))

    def test_missing_argument(self) -> None:
        with self.assertRaises(AsmError) as ctx:
            assemble("ldc")
        self.assertIn("ожидался один аргумент", str(ctx.exception))

    def test_bad_number(self) -> None:
        with self.assertRaises(AsmError) as ctx:
            assemble("ldc abc")
        self.assertIn("неверное число", str(ctx.exception))

    def test_negative(self) -> None:
        with self.assertRaises(AsmError) as ctx:
            assemble("ldc -1")
        self.assertIn("отрицательное число", str(ctx.exception))

class TestStage1Cli(unittest.TestCase):

    def test_parse_args(self) -> None:
        args = parse_args([
            "--source", "a.asm",
            "--output", "a.bin",
            "--test-mode", "on",
        ])
        self.assertEqual(args.source, "a.asm")
        self.assertEqual(args.output, "a.bin")
        self.assertTrue(args.test_mode)

    def test_missing_source(self) -> None:
        args = parse_args(["--output", "a.bin", "--test-mode", "off"])
        with self.assertRaises(ConfigError) as ctx:
            validate_config(args)
        self.assertIn("исходному файлу", str(ctx.exception))

    def test_spec_stdout(self) -> None:
        buf = io.StringIO()
        argv = [
            "--source",
            str(SPEC),
            "--output",
            "build/spec.bin",
            "--test-mode",
            "on",
        ]
        with redirect_stdout(buf):
            _run(argv)
        self.assertEqual(buf.getvalue(), SPEC_TEXT)
        self.assertFalse((ROOT / "build" / "spec.bin").exists())

    def test_missing_file(self) -> None:
        buf = io.StringIO()
        argv = [
            "--source",
            "programs/missing.asm",
            "--output",
            "build/out.bin",
            "--test-mode",
            "on",
        ]
        with redirect_stdout(buf):
            with self.assertRaises(SystemExit) as ctx:
                _run(argv)
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("файл не найден", buf.getvalue())

def _run(argv: list[str]) -> None:
    import sys

    old = sys.argv
    sys.argv = ["assembler", *argv]
    try:
        main()
    finally:
        sys.argv = old

if __name__ == "__main__":
    unittest.main()
