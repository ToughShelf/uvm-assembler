LDC_CODE = 46
LDC_BITS = 27
LDM_CODE = 60
LDM_BITS = 24
STM_CODE = 78
STM_BITS = 8
NOT_CODE = 15
NOT_BITS = 24
COMMAND_WORDS = 2
MIN_VALUE = 0

COMMANDS: dict[str, tuple[int, int]] = {
    "ldc": (LDC_CODE, LDC_BITS),
    "ldm": (LDM_CODE, LDM_BITS),
    "stm": (STM_CODE, STM_BITS),
    "not": (NOT_CODE, NOT_BITS),
}

class AsmError(ValueError):

    def __init__(self, line: int, message: str) -> None:
        self.line = line
        if line:
            text = f"строка {line}: {message}"
        else:
            text = message
        super().__init__(text)

def assemble(text: str) -> list[dict[str, int]]:
    program: list[dict[str, int]] = []
    for line_no, raw in enumerate(text.splitlines(), start=1):
        command = _parse_line(raw, line_no)
        if command is not None:
            program.append(command)
    return program

def format_program(program: list[dict[str, int]]) -> str:
    lines = [f"A={item['A']}, B={item['B']}" for item in program]
    if not lines:
        return ""
    return "\n".join(lines) + "\n"

def instruction_size(opcode: int) -> int:
    bits = _bits_of(opcode)
    return (7 + bits + 7) // 8

def encode_instruction(item: dict[str, int]) -> bytes:
    opcode = item["A"]
    value = item["B"]
    size = instruction_size(opcode)
    word = opcode | (value << 7)
    return word.to_bytes(size, "little")

def decode_instruction(data: bytes) -> dict[str, int]:
    if not data:
        raise AsmError(0, "пустая команда")
    opcode = data[0] & 0x7F
    bits = _bits_of(opcode)
    size = instruction_size(opcode)
    if len(data) != size:
        raise AsmError(0, "неверная длина команды")
    word = int.from_bytes(data, "little")
    value = (word >> 7) & ((1 << bits) - 1)
    return {"A": opcode, "B": value}

def encode_program(program: list[dict[str, int]]) -> bytes:
    parts = [encode_instruction(item) for item in program]
    return b"".join(parts)

def format_code(program: list[dict[str, int]]) -> str:
    lines: list[str] = []
    for item in program:
        data = encode_instruction(item)
        parts = [f"0x{byte:02X}" for byte in data]
        lines.append(", ".join(parts))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"

def _bits_of(opcode: int) -> int:
    for code, bits in COMMANDS.values():
        if code == opcode:
            return bits
    raise AsmError(0, f"неизвестный код операции: {opcode}")

def _parse_line(raw: str, line_no: int) -> dict[str, int] | None:
    code = raw.split(";", 1)[0].strip()
    if not code:
        return None
    parts = code.split()
    mnemonic = parts[0].lower()
    if mnemonic not in COMMANDS:
        raise AsmError(line_no, f"неизвестная команда: {parts[0]}")
    if len(parts) != COMMAND_WORDS:
        raise AsmError(line_no, "ожидался один аргумент")
    opcode, bits = COMMANDS[mnemonic]
    value = _parse_number(parts[1], line_no)
    limit = (1 << bits) - 1
    if value > limit:
        raise AsmError(
            line_no,
            f"значение поля B вне диапазона: {value}",
        )
    return {"A": opcode, "B": value}

def _parse_number(token: str, line_no: int) -> int:
    try:
        if token.lower().startswith("0x"):
            value = int(token, 16)
        else:
            value = int(token, 10)
    except ValueError:
        raise AsmError(line_no, f"неверное число: {token}") from None
    if value < MIN_VALUE:
        raise AsmError(line_no, f"отрицательное число: {token}")
    return value
