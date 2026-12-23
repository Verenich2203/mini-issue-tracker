"""Чисті функції фільтрації заявок. Шар не знає про HTTP і БД."""


def matches_priority(issue: dict, value: str | None) -> bool:
    if value is None:
        return True
    return issue["priority"] == value
