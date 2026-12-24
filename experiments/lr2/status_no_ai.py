"""Гілка без AI: не виконана. Заготовка для студента; писати без AI, не дивлячись у priority_ai.py.

Контракт: value=None означає «не фільтрувати»; інше значення порівнюється з
issue["status"] точно; функція не змінює вхід і не звертається до БД.
"""


def matches_status(issue: dict, value: str | None) -> bool:
    raise NotImplementedError
