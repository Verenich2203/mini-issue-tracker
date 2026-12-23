# Зрізи Mini Issue Tracker

Правила тут не повторюються: читай їх за посиланнями в docs/.

## A. Створення й читання

- Код (app/): schemas.py, services.py, routes.py, database.py
- Тести (tests/): conftest.py, test_issues.py
- Читати: docs/api-contract.md, розділи «POST /issues», «GET /issues», «GET /issues/{id}»; docs/requirements.md, розділи 4.1 і 4.4
- Критерії: docs/requirements.md, US-01, US-02, AC-06-04, AC-07-05
- Сценарії: T01, T02, T03, T13

## B. Зміни й стани

- Код (app/): schemas.py, services.py, routes.py
- Тести (tests/): test_issues.py
- Читати: docs/api-contract.md, розділи «PATCH /issues/{id}», «PATCH /issues/{id}/status»; docs/requirements.md, розділи 5, 6 і 7
- Критерії: docs/requirements.md, US-04, US-05, US-06
- Сценарії: T07, T08, T09, T10, T14

## C. Коментарі

- Код (app/): schemas.py, services.py, routes.py
- Тести (tests/): test_comments.py
- Читати: docs/api-contract.md, розділи «POST /issues/{id}/comments», «GET /issues/{id}/comments»; docs/requirements.md, розділ 4.2
- Критерії: docs/requirements.md, US-07
- Сценарії: T11, T12

## D. Фільтри

- Код (app/): services.py, routes.py
- Тести (tests/): test_issues.py
- Читати: docs/api-contract.md, розділ «GET /issues»
- Критерії: docs/requirements.md, US-03
- Сценарії: T04, T05, T06
