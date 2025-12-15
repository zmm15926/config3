import json
import argparse
from typing import List, Dict, Any

def mask(n: int) -> int:
    return (1 << n) - 1

def load_const(b: int, c: int) -> bytes:
    cmd = 0
    cmd |= 9
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(30)) << 28
    return cmd.to_bytes(8, 'little')

def read_mem(b: int, c: int, d: int) -> bytes:
    cmd = 0
    cmd |= 15
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(8)) << 28
    cmd |= (d & mask(24)) << 36
    return cmd.to_bytes(8, 'little')

def write_mem(b: int, c: int) -> bytes:
    cmd = 0
    cmd |= 14
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(24)) << 28
    return cmd.to_bytes(7, 'little')

def encode_max(b: int, c: int, d: int) -> bytes:
    cmd = 5
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(24)) << 28
    cmd |= (d & mask(24)) << 52
    return cmd.to_bytes(10, 'little')

# Проверки из спецификации УВМ
assert list(load_const(992, 166)) == [0x09, 0x3E, 0x00, 0x60, 0x0A, 0x00, 0x00, 0x00]
assert list(read_mem(433, 3, 819)) == [0x1F, 0x1B, 0x00, 0x30, 0x30, 0x33, 0x00, 0x00]
assert list(write_mem(461, 638)) == [0xDE, 0x1C, 0x00, 0xE0, 0x27, 0x00, 0x00]
assert list(encode_max(771, 246, 700)) == [0x35, 0x30, 0x00, 0x60, 0x0F, 0x00, 0xC0, 0x2B, 0x00, 0x00]

def assemble_program(asm: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Преобразует JSON в промежуточное представление (IR)"""
    ir = []
    for instr in asm:
        op = instr['op']
        if op == "LOAD_CONST":
            ir.append({"op": "LOAD_CONST", "a": 9, "b": instr['b'], "c": instr['c']})
        elif op == "READ_MEM":
            ir.append({"op": "READ_MEM", "a": 15, "b": instr['b'], "c": instr['c'], "d": instr['d']})
        elif op == "WRITE_MEM":
            ir.append({"op": "WRITE_MEM", "a": 14, "b": instr['b'], "c": instr['c']})
        elif op == "MAX":
            ir.append({"op": "MAX", "a": 5, "b": instr['b'], "c": instr['c'], "d": instr['d']})
        else:
            raise ValueError(f"Неизвестная команда: {op}")
    return ir

def ir_to_binary(ir: List[Dict[str, Any]]) -> bytes:
    binary = b""
    for instr in ir:
        op = instr['op']
        if op == "LOAD_CONST":
            binary += load_const(instr['b'], instr['c'])
        elif op == "READ_MEM":
            binary += read_mem(instr['b'], instr['c'], instr['d'])
        elif op == "WRITE_MEM":
            binary += write_mem(instr['b'], instr['c'])
        elif op == "MAX":
            binary += encode_max(instr['b'], instr['c'], instr['d'])
        else:
            raise ValueError(f"Неизвестная команда в IR: {op}")
    return binary

def bytes_to_hex_list(data: bytes) -> str:
    return "[" + ", ".join(f"0x{b:02X}" for b in data) + "]"

def main():
    parser = argparse.ArgumentParser(description="УВМ Ассемблер — Этапы 1 и 2")
    parser.add_argument("input", help="Путь к входному JSON-файлу")
    parser.add_argument("output", help="Путь к выходному бинарному файлу")
    parser.add_argument("--test", action="store_true", help="Тестовый режим: вывести байты")

    args = parser.parse_args()

    with open(args.input, 'r', encoding='utf-8') as f:
        asm = json.load(f)

    ir = assemble_program(asm)
    binary = ir_to_binary(ir)

    print(f"Ассемблировано команд: {len(ir)}")

    if args.test:
        print(bytes_to_hex_list(binary))
    else:
        with open(args.output, 'wb') as f:
            f.write(binary)

if __name__ == "__main__":
    main()