"""Секундомір для гілки без AI: python experiments/lr2/run_no_ai.py

Запустіть, напишіть matches_status у status_no_ai.py, збережіть файл і натисніть Enter.
Скрипт перевіряє рішення, а після успіху дописує рядок у docs/experiment-lr2.csv.
"""

import csv
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV = HERE.parent.parent / "docs" / "experiment-lr2.csv"

input("Enter, щоб почати відлік... ")
start = time.monotonic()
attempts, first = 0, ""
while True:
    input("Напишіть функцію, збережіть status_no_ai.py і натисніть Enter... ")
    attempts += 1
    result = subprocess.run(
        [sys.executable, HERE / "check_predicates.py", "no-ai"], capture_output=True, text=True
    )
    print(result.stdout)
    first = first or result.stdout.split()[-1]
    if result.returncode == 0:
        break
seconds = round(time.monotonic() - start, 1)
row = ["matches_status", "Веренич Г. Е.", "no-AI", "N/A", seconds, first, attempts - 1, "N/A", "N/A"]
with CSV.open("a", newline="", encoding="utf-8") as file:
    csv.writer(file).writerow(row)
print(f"Час: {seconds} с. Рядок додано в {CSV.name}.")
