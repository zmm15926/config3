import json
import sys
import argparse
from typing import List, Dict, Any

def mask(n: int) -> int:
    return (1 << n) - 1  # Более надёжно для больших n

def load_const(b: int, c: int) -> bytes:
    cmd = 0
    cmd |= 9
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(30)) << 28
    return cmd.to_bytes(length=8, byteorder='little')

def read_mem(b: int, c: int, d: int) -> bytes:
    cmd = 0
    cmd |= 15
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(8)) << 28
    cmd |= (d & mask(24)) << 36
    return cmd.to_bytes(length=8, byteorder='little')

def write_mem(b: int, c: int) -> bytes:
    cmd = 0
    cmd |= 14
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(24)) << 28
    return cmd.to_bytes(length=7, byteorder='little')

def encode_max(b: int, c: int, d: int) -> bytes:
    cmd = 5
    cmd |= (b & mask(24)) << 4
    cmd |= (c & mask(24)) << 28
    cmd |= (d & mask(24)) << 52
    return cmd.to_bytes(length=10, byteorder='little')

# Проверки (можно оставить — они помогают при разработке)
assert list(load_const(b=992, c=166)) == [0x09, 0x3E, 0x00, 0x60, 0x0A, 0x00, 0x00, 0x00]
assert list(read_mem(433, 3, 819)) == [0x1F, 0x1B, 0x00, 0x30, 0x30, 0x33, 0x00, 0x00]
assert list(write_mem(461, 638)) == [0xDE, 0x1C, 0x00, 0xE0, 0x27, 0x00, 0x00]
assert list(encode_max(771, 246, 700)) == [0x35, 0x30, 0x00, 0x60, 0x0F, 0x00, 0xC0, 0x2B, 0x00, 0x00]

def assemble_program(asm: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Convert JSON assembly to internal representation (IR)"""
    ir = []
    for instr in asm:
        op = instr['op']
        if op == "LOAD_CONST":
            b, c = instr['b'], instr['c']
            ir.append({"op": "LOAD_CONST", "a": 9, "b": b, "c": c})
        elif op == "READ_MEM":
            b, c, d = instr['b'], instr['c'], instr['d']
            ir.append({"op": "READ_MEM", "a": 15, "b": b, "c": c, "d": d})
        elif op == "WRITE_MEM":
            b, c = instr['b'], instr['c']
            ir.append({"op": "WRITE_MEM", "a": 14, "b": b, "c": c})
        elif op == "MAX":
            b, c, d = instr['b'], instr['c'], instr['d']
            ir.append({"op": "MAX", "a": 5, "b": b, "c": c, "d": d})
        else:
            raise ValueError(f"Unknown operation: {op}")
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
            raise ValueError(f"Unknown op in IR: {op}")
    return binary

def print_ir(ir: List[Dict[str, Any]]):
    for instr in ir:
        fields = {k: v for k, v in instr.items() if k != 'op'}
        print(f"{instr['op']}: {fields}")

def main():
    parser = argparse.ArgumentParser(description="УВМ Ассемблер (Этап 1)")
    parser.add_argument("input", help="Путь к входному JSON-файлу")
    parser.add_argument("output", help="Путь к выходному бинарному файлу")
    parser.add_argument("--test", action="store_true", help="Режим тестирования: вывести IR")

    args = parser.parse_args()
    with open(args.input, 'r', encoding='utf-8') as f:
        asm = json.load(f)

    ir = assemble_program(asm)

    if args.test:
        print_ir(ir)
    else:
        binary = ir_to_binary(ir)
        with open(args.output, 'wb') as f:
            f.write(binary)

if __name__ == "__main__":
    main()