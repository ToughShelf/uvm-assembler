from pathlib import Path

from src.asm import AsmError, assemble, encode_program, format_code
from src.config import ConfigError, parse_args, validate_config

def load_source(path: str) -> str:
    file_path = Path(path)
    if not file_path.is_file():
        raise AsmError(0, f"файл не найден: {path}")
    try:
        return file_path.read_text(encoding="utf-8")
    except OSError as error:
        message = f"не удалось прочитать файл: {error}"
        raise AsmError(0, message) from error

def write_binary(path: str, data: bytes) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        file_path.write_bytes(data)
    except OSError as error:
        message = f"не удалось записать файл: {error}"
        raise AsmError(0, message) from error

def main() -> None:
    args = parse_args()
    try:
        validate_config(args)
        program = assemble(load_source(args.source))
        data = encode_program(program)
        write_binary(args.output, data)
        if args.test_mode:
            print(format_code(program), end="")
        print(f"Размер двоичного файла: {len(data)} байт")
    except (ConfigError, AsmError) as error:
        print(f"Ошибка: {error}")
        raise SystemExit(1) from error

if __name__ == "__main__":
    main()
