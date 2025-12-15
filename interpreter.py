import sys
import json
import argparse
from typing import List

def mask(n: int) -> int:
    return (1 << n) - 1

def run(bytecode: bytes, start: int, end: int) -> List[int]:
    # Память данных: 1024 ячейки (0–1023)
    memory = [0] * 1024
    pc = 0

    while pc < len(bytecode):
        first_byte = bytecode[pc]
        opcode = first_byte & 0x0F  # биты 0–3

        if opcode == 9:  # LOAD_CONST
            if pc + 8 > len(bytecode):
                raise RuntimeError("Обрезанная команда LOAD_CONST")
            word = int.from_bytes(bytecode[pc:pc+8], 'little')
            b = (word >> 4) & mask(24)
            c = (word >> 28) & mask(30)
            if 0 <= b < 1024:
                memory[b] = c
            pc += 8

        elif opcode == 15:  # READ_MEM
            if pc + 8 > len(bytecode):
                raise RuntimeError("Обрезанная команда READ_MEM")
            word = int.from_bytes(bytecode[pc:pc+8], 'little')
            b = (word >> 4) & mask(24)
            c = (word >> 28) & mask(8)
            d = (word >> 36) & mask(24)
            src_addr = memory[d] + c
            if 0 <= src_addr < 1024 and 0 <= b < 1024:
                memory[b] = memory[src_addr]
            pc += 8

        elif opcode == 14:  # WRITE_MEM
            if pc + 7 > len(bytecode):
                raise RuntimeError("Обрезанная команда WRITE_MEM")
            word = int.from_bytes(bytecode[pc:pc+7], 'little')
            b = (word >> 4) & mask(24)
            c = (word >> 28) & mask(24)
            dst_addr = memory[b]
            if 0 <= dst_addr < 1024 and 0 <= c < 1024:
                memory[dst_addr] = memory[c]
            pc += 7

        elif opcode == 5:  # MAX — пропускаем на Этапе 3
            pc += 10

        else:
            raise RuntimeError(f"Неизвестный opcode {opcode} по адресу {pc}")

    if not (0 <= start <= end < 1024):
        raise ValueError("Некорректный диапазон памяти")
    return memory[start:end+1]

def parse_range(range_str: str) -> tuple[int, int]:
    try:
        start, end = map(int, range_str.split('-'))
        if start > end:
            raise ValueError
        return start, end
    except:
        raise ValueError("Используйте формат: START-END (например, 500-510)")

def main():
    parser = argparse.ArgumentParser(description="УВМ Интерпретатор — Этап 3")
    parser.add_argument("program", help="Бинарный файл программы (.bin)")
    parser.add_argument("dump", help="Файл дампа памяти (JSON)")
    parser.add_argument("--range", required=True, help="Диапазон адресов, например: 500-510")

    args = parser.parse_args()

    try:
        with open(args.program, 'rb') as f:
            bytecode = f.read()
    except FileNotFoundError:
        sys.exit(f"Ошибка: файл '{args.program}' не найден")

    try:
        start, end = parse_range(args.range)
    except ValueError as e:
        sys.exit(f"Ошибка диапазона: {e}")

    try:
        result = run(bytecode, start, end)
    except Exception as e:
        sys.exit(f"Ошибка выполнения: {e}")

    dump_data = {
        "start_address": start,
        "end_address": end,
        "memory": result
    }

    with open(args.dump, 'w', encoding='utf-8') as f:
        json.dump(dump_data, f, indent=2, ensure_ascii=False)

    print(f" Выполнено. Дамп [{start}-{end}] сохранён в '{args.dump}'")

if __name__ == "__main__":
    main()