import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.asm import (
    assemble,
    decode_instruction,
    encode_instruction,
    encode_program,
)
from src.interpreter import main
from src.machine import Machine, MachineError

ROOT = Path(__file__).resolve().parent.parent
COPY = ROOT / "programs" / "copy_array.asm"
VALUES = [11, 22, 33, 44, 55]

class TestStage3Execute(unittest.TestCase):

    def test_decode_roundtrip(self) -> None:
        item = assemble("ldc 300")[0]
        raw = encode_instruction(item)
        self.assertEqual(decode_instruction(raw), item)

    def test_ldc_pushes(self) -> None:
        machine = _run_text("ldc 300\n")
        self.assertEqual(machine.stack, [300])

    def test_store_and_load(self) -> None:
        text = "ldc 100\nldc 7\nstm 2\nldm 102\n"
        machine = _run_text(text)
        self.assertEqual(machine.memory[102], 7)
        self.assertEqual(machine.stack, [7])

    def test_underflow(self) -> None:
        with self.assertRaises(MachineError) as ctx:
            _run_text("stm 0\n")
        self.assertIn("стеке", str(ctx.exception))

    def test_not_is_not_executed(self) -> None:
        with self.assertRaises(MachineError) as ctx:
            _run_text("not 1\n")
        self.assertIn("not", str(ctx.exception))

    def test_copy_array(self) -> None:
        machine = _run_text(COPY.read_text(encoding="utf-8"))
        source = [machine.memory[300 + i] for i in range(5)]
        target = [machine.memory[400 + i] for i in range(5)]
        self.assertEqual(source, VALUES)
        self.assertEqual(target, VALUES)
        self.assertEqual(machine.stack, [])

class TestStage3Cli(unittest.TestCase):

    def test_dump_range(self) -> None:
        text = COPY.read_text(encoding="utf-8")
        code = encode_program(assemble(text))
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "copy.bin"
            dump = Path(folder) / "dump.json"
            binary.write_bytes(code)
            buf = io.StringIO()
            with redirect_stdout(buf):
                _run_cli(str(binary), str(dump), "300-404")
            payload = json.loads(dump.read_text(encoding="utf-8"))
            self.assertEqual(payload["start"], 300)
            self.assertEqual(payload["end"], 404)
            cells = payload["memory"]
            self.assertEqual(cells[0:5], VALUES)
            self.assertEqual(cells[100:105], VALUES)
            self.assertIn("Дамп записан", buf.getvalue())

    def test_missing_range(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            with self.assertRaises(SystemExit) as ctx:
                _run_cli("a.bin", "a.json", None)
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("диапазон", buf.getvalue())

def _run_text(text: str) -> Machine:
    code = encode_program(assemble(text))
    machine = Machine(code)
    machine.run()
    return machine

def _run_cli(binary: str, dump: str, addr_range: str | None) -> None:
    import sys

    argv = ["interpreter", "--input", binary, "--dump", dump]
    if addr_range is not None:
        argv.extend(["--range", addr_range])
    old = sys.argv
    sys.argv = argv
    try:
        main()
    finally:
        sys.argv = old

if __name__ == "__main__":
    unittest.main()
