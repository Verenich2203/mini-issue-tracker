"""Матриця T0/T1 × R0, M1-M3: python scripts/mutation_matrix.py КОМІТ_T1

Для кожної пари бере app/ з коміту коду і tests/ з коміту тестів у тимчасову теку,
тому робоча копія не змінюється. Прогони незалежні й ідуть паралельно.
"""

import re
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

CODE = {"R0": "lab02-implemented", "M1": "lab03/m1", "M2": "lab03/m2", "M3": "lab03/m3"}
TESTS = {"T0": "lab02-implemented", "T1": sys.argv[1]}
OUT = Path("reports/lr3")


def short(ref: str) -> str:
    command = ["git", "rev-parse", "--short", f"{ref}^{{commit}}"]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


def extract(ref: str, folder: str, target: str) -> None:
    archive = subprocess.run(
        ["git", "archive", ref, folder, "pyproject.toml"], capture_output=True, check=True
    )
    with tarfile.open(fileobj=BytesIO(archive.stdout)) as tar:
        tar.extractall(target, filter="data")


def run(pair: tuple[str, str]) -> str:
    code, tests = pair
    with tempfile.TemporaryDirectory() as folder:
        extract(CODE[code], "app", folder)
        extract(TESTS[tests], "tests", folder)
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short"]
        result = subprocess.run(command, cwd=folder, capture_output=True, text=True)
        log = result.stdout.replace(str(Path(folder).resolve()), ".").replace(folder, ".")
    log = re.sub(r"\S*/\.venv/", ".venv/", log)
    log = re.sub(r"/\S*/pytest-of-[^/]+/", "tmp/", log)
    log = re.sub(r"/\S*?/lib/python3", "python/lib/python3", log)
    header = f"code {code} {short(CODE[code])} | tests {tests} {short(TESTS[tests])}\n"
    (OUT / f"run-{tests.lower()}-{code.lower()}.txt").write_text(header + log, encoding="utf-8")
    failed = re.findall(r"^FAILED (\S+)", log, re.M)
    lines = [f"## {code} × {tests}: {log.strip().splitlines()[-1]}"]
    return "\n".join(lines + [f"- {name}" for name in failed])


if __name__ == "__main__":
    pairs = [(code, tests) for code in CODE for tests in TESTS]
    with ThreadPoolExecutor(4) as pool:
        text = "\n".join(pool.map(run, pairs))
    (OUT / "matrix.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
