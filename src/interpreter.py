import argparse
import json
from pathlib import Path

from src.asm import MIN_VALUE, AsmError
from src.machine import Machine, MachineError

RANGE_PARTS = 2

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины",
    )
    parser.add_argument(
        "--input",
        dest="binary",
        default=None,
        help="Путь к бинарному файлу программы",
    )
    parser.add_argument(
        "--dump",
        dest="dump",
        default=None,
        help="Путь к JSON-дампу памяти",
    )
    parser.add_argument(
        "--range",
        dest="addr_range",
        default=None,
        help="Диапазон адресов начала-конца",
    )
    return parser.parse_args(argv)

def parse_range(text: str) -> tuple[int, int]:
    parts = text.split("-")
    if len(parts) != RANGE_PARTS:
        raise MachineError("диапазон задаётся как начало-конец")
    try:
        start = int(parts[0])
        end = int(parts[1])
    except ValueError as error:
        raise MachineError(
            "диапазон задаётся как начало-конец",
        ) from error
    if start < MIN_VALUE or end < start:
        raise MachineError("неверный диапазон адресов")
    return start, end

def load_binary(path: str) -> bytes:
    file_path = Path(path)
    if not file_path.is_file():
        raise MachineError(f"файл не найден: {path}")
    try:
        return file_path.read_bytes()
    except OSError as error:
        message = f"не удалось прочитать файл: {error}"
        raise MachineError(message) from error

def dump_memory(
    memory: dict[int, int],
    start: int,
    end: int,
    path: str,
) -> None:
    cells = [memory.get(addr, 0) for addr in range(start, end + 1)]
    payload = {"start": start, "end": end, "memory": cells}
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2) + "\n"
    try:
        file_path.write_text(text, encoding="utf-8")
    except OSError as error:
        message = f"не удалось записать дамп: {error}"
        raise MachineError(message) from error

def main() -> None:
    args = parse_args()
    try:
        if not args.binary:
            raise MachineError("не задан путь к программе")
        if not args.dump:
            raise MachineError("не задан путь к дампу")
        if not args.addr_range:
            raise MachineError("не задан диапазон адресов")
        start, end = parse_range(args.addr_range)
        machine = Machine(load_binary(args.binary))
        machine.run()
        dump_memory(machine.memory, start, end, args.dump)
        print(f"Дамп записан: {args.dump}")
    except (MachineError, AsmError) as error:
        print(f"Ошибка: {error}")
        raise SystemExit(1) from error

if __name__ == "__main__":
    main()
