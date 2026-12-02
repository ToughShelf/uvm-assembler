import json
import tempfile
import unittest
from pathlib import Path

from src.asm import assemble, encode_program
from src.interpreter import main
from src.machine import WORD_MASK, Machine

ROOT = Path(__file__).resolve().parent.parent
CASES = (
    ("vector_a.asm", 600, (0, 1, 2, 3, 4)),
    ("vector_b.asm", 700, (10, 20, 30, 40, 50)),
    ("vector_c.asm", 800, (255, 300, 1024, 7, 65535)),
)

class TestStage5Vectors(unittest.TestCase):

    def test_inplace_not(self) -> None:
        for name, base, values in CASES:
            with self.subTest(program=name):
                path = ROOT / "programs" / name
                machine = _run_text(path.read_text(encoding="utf-8"))
                got = [machine.memory[base + i] for i in range(5)]
                self.assertEqual(got, _inverted(values))
                self.assertNotEqual(list(got), list(values))
                self.assertEqual(machine.stack, [])

    def test_dumps_match(self) -> None:
        for name, base, values in CASES:
            with self.subTest(program=name):
                source = ROOT / "programs" / name
                text = source.read_text(encoding="utf-8")
                code = encode_program(assemble(text))
                span = f"{base}-{base + 4}"
                with tempfile.TemporaryDirectory() as folder:
                    binary = Path(folder) / "vector.bin"
                    dump = Path(folder) / "dump.json"
                    binary.write_bytes(code)
                    _run_cli(str(binary), str(dump), span)
                    payload = json.loads(
                        dump.read_text(encoding="utf-8"),
                    )
                    self.assertEqual(payload["start"], base)
                    self.assertEqual(payload["end"], base + 4)
                    self.assertEqual(
                        payload["memory"],
                        _inverted(values),
                    )

def _inverted(values: tuple[int, ...]) -> list[int]:
    return [(~item) & WORD_MASK for item in values]

def _run_text(text: str) -> Machine:
    code = encode_program(assemble(text))
    machine = Machine(code)
    machine.run()
    return machine

def _run_cli(binary: str, dump: str, addr_range: str) -> None:
    import sys

    old = sys.argv
    sys.argv = [
        "interpreter",
        "--input",
        binary,
        "--dump",
        dump,
        "--range",
        addr_range,
    ]
    try:
        main()
    finally:
        sys.argv = old

if __name__ == "__main__":
    unittest.main()
