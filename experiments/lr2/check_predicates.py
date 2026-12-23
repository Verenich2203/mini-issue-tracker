"""Однакові за логікою перевірки для matches_status і matches_priority.

Запуск: python experiments/lr2/check_predicates.py [ai|no-ai]
"""

import sys


def run(func, field: str, good: str, other: str) -> tuple[int, int]:
    issue = {"id": 1, "title": "Заявка", field: good}
    checks = {
        "None не фільтрує": lambda: func(issue, None) is True,
        "точний збіг": lambda: func(issue, good) is True,
        "інше значення": lambda: func(issue, other) is False,
        "інший регістр": lambda: func(issue, good.swapcase()) is False,
        "порожній рядок не є None": lambda: func(issue, "") is False,
        "вхід не змінено": lambda: issue == {"id": 1, "title": "Заявка", field: good},
    }
    passed = 0
    for name, check in checks.items():
        try:
            ok = check()
        except Exception as exc:
            ok, name = False, f"{name} ({type(exc).__name__})"
        passed += ok
        print("PASS" if ok else "FAIL", name)
    print(f"{passed}/{len(checks)}")
    return passed, len(checks)


def run_branch(branch: str) -> tuple[int, int]:
    if branch == "ai":
        from priority_ai import matches_priority

        return run(matches_priority, "priority", "high", "low")
    from status_no_ai import matches_status

    return run(matches_status, "status", "OPEN", "CLOSED")


if __name__ == "__main__":
    passed, total = run_branch(sys.argv[1] if len(sys.argv) > 1 else "ai")
    sys.exit(passed != total)
