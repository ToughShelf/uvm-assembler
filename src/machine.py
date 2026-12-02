from src.asm import (
    LDC_CODE,
    LDM_CODE,
    MIN_VALUE,
    NOT_CODE,
    STM_CODE,
    AsmError,
    decode_instruction,
    instruction_size,
)

NOT_OPCODE = NOT_CODE
STORE_DEPTH = 2
BYTE_MAX = 255
WORD_MASK = 0xFFFFFFFF

class MachineError(ValueError):
    pass

class Machine:

    def __init__(self, code: bytes) -> None:
        self.memory: dict[int, int] = {}
        for address, byte in enumerate(code):
            self.memory[address] = byte
        self.code_len = len(code)
        self.stack: list[int] = []
        self.pc = 0

    def run(self) -> None:
        while self.pc < self.code_len:
            self._step()

    def _step(self) -> None:
        first = self._code_byte(self.pc)
        opcode = first & 0x7F
        try:
            size = instruction_size(opcode)
        except AsmError as error:
            raise MachineError(
                f"адрес {self.pc}: {error}",
            ) from error
        end = self.pc + size
        if end > self.code_len:
            raise MachineError(
                f"адрес {self.pc}: команда выходит за программу",
            )
        raw = bytes(self._code_byte(self.pc + i) for i in range(size))
        item = decode_instruction(raw)
        self._execute(item)
        self.pc = end

    def _execute(self, item: dict[str, int]) -> None:
        opcode = item["A"]
        value = item["B"]
        if opcode == LDC_CODE:
            self.stack.append(value)
            return
        if opcode == LDM_CODE:
            self.stack.append(self.memory.get(value, 0))
            return
        if opcode == STM_CODE:
            self._store(value)
            return
        if opcode == NOT_OPCODE:
            self._bit_not(value)
            return
        raise MachineError(f"неизвестная команда: {opcode}")

    def _bit_not(self, address: int) -> None:
        if not self.stack:
            raise MachineError("недостаточно элементов на стеке")
        value = self.stack.pop()
        if address < MIN_VALUE:
            raise MachineError("отрицательный адрес")
        self.memory[address] = (~value) & WORD_MASK

    def _store(self, offset: int) -> None:
        if len(self.stack) < STORE_DEPTH:
            raise MachineError("недостаточно элементов на стеке")
        stored = self.stack.pop()
        base = self.stack.pop()
        address = base + offset
        if address < MIN_VALUE:
            raise MachineError("отрицательный адрес")
        self.memory[address] = stored

    def _code_byte(self, address: int) -> int:
        value = self.memory.get(address, 0)
        if not MIN_VALUE <= value <= BYTE_MAX:
            raise MachineError(
                f"адрес {address}: ячейка не является байтом команды",
            )
        return value
