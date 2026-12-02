import json
import tempfile
import unittest
from pathlib import Path

from src.asm import assemble, encode_program
from src.interpreter import main
from src.machine import Machine, MachineError

ROOT = Path(__file__).resolve().parent.parent
PROG = ROOT / "programs" / "bit_not.asm"

class TestStage4Not(unittest.TestCase):

    def test_known_values(self) -> None:
        machine = _run_text(PROG.read_text(encoding="utf-8"))
        self.assertEqual(machine.memory[500], 0xFFFFFFFF)
        self.assertEqual(machine.memory[501], 0xFFFFFFFE)
        self.assertEqual(machine.memory[502], 0xFFFFFF00)
        self.assertEqual(machine.memory[510], 300)
        self.assertEqual(machine.memory[511], 0xFFFFFED3)
        self.assertEqual(machine.stack, [])

    def test_double_not(self) -> None:
        text = "ldc 0\nnot 20\nldm 20\nnot 21\n"
        machine = _run_text(text)
        self.assertEqual(machine.memory[20], 0xFFFFFFFF)
        self.assertEqual(machine.memory[21], 0)

    def test_empty_stack(self) -> None:
        with self.assertRaises(MachineError) as ctx:
            _run_text("not 20\n")
        self.assertIn("стеке", str(ctx.exception))

class TestStage4Dump(unittest.TestCase):

    def test_dump_contains_results(self) -> None:
        text = PROG.read_text(encoding="utf-8")
        code = encode_program(assemble(text))
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "not.bin"
            dump = Path(folder) / "dump.json"
            binary.write_bytes(code)
            _run_cli(str(binary), str(dump))
            payload = json.loads(dump.read_text(encoding="utf-8"))
            cells = payload["memory"]
            self.assertEqual(cells[0], 0xFFFFFFFF)
            self.assertEqual(cells[1], 0xFFFFFFFE)
            self.assertEqual(cells[2], 0xFFFFFF00)
            self.assertEqual(cells[11], 0xFFFFFED3)

def _run_text(text: str) -> Machine:
    code = encode_program(assemble(text))
    machine = Machine(code)
    machine.run()
    return machine

def _run_cli(binary: str, dump: str) -> None:
    import sys

    old = sys.argv
    sys.argv = [
        "interpreter",
        "--input",
        binary,
        "--dump",
        dump,
        "--range",
        "500-511",
    ]
    try:
        main()
    finally:
        sys.argv = old

if __name__ == "__main__":
    unittest.main()
