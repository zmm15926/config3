Программы записываются в формате JSON. Каждая команда — объект с полем "op" и операндами.
[
  {"op": "LOAD_CONST", "b": 992, "c": 166},
  {"op": "READ_MEM", "b": 433, "c": 3, "d": 819},
  {"op": "WRITE_MEM", "b": 461, "c": 638},
  {"op": "MAX", "b": 771, "c": 246, "d": 700}
]

# Собрать в бинарный файл
python conf1.py test.json test.bin

# Тестовый режим: вывести байты машинного кода
python main.py program.json program.bin --test

# Выполнить бинарник и сохранить дамп памяти
python interpreter.py test.bin memory_dump.json --range 400-500
