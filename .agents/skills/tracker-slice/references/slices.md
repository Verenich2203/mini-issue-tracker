# Зрізи Mini Issue Tracker

Правила тут не повторюються: читай їх за посиланнями в docs/.
Номери T-xx задано методичкою ЛР2; став у коментарі до тесту саме їх.

## A. Створення й читання

- Код (app/): schemas.py, services.py, routes.py, database.py
- Тести (tests/): conftest.py, test_issues.py
- Читати: docs/api-contract.md, розділи «POST /issues», «GET /issues», «GET /issues/{id}»; docs/requirements.md, розділи 4.1 і 4.4
- Критерії: docs/requirements.md, US-01, US-02, AC-06-04, AC-07-05
- Сценарії: T01 мінімальне створення; T02 межі title; T03 список, деталі, 404; T13 збереження після перезапуску

## B. Зміни й стани

- Код (app/): schemas.py, services.py, routes.py, database.py
- Тести (tests/): test_issues.py
- Читати: docs/api-contract.md, розділи «PATCH /issues/{id}», «PATCH /issues/{id}/status»; docs/requirements.md, розділи 5, 6 і 7
- Критерії: docs/requirements.md, US-04, US-05, US-06
- Сценарії: T07 частковий PATCH і null; T08 призначення, зняття, невідомий виконавець; T09 дозволений перехід і повтор статусу; T10 заборона повторного відкриття; T14 порожній PATCH, невідоме поле, status у загальному PATCH

## C. Коментарі

- Код (app/): schemas.py, services.py, routes.py, database.py
- Тести (tests/): test_comments.py
- Читати: docs/api-contract.md, розділи «POST /issues/{id}/comments», «GET /issues/{id}/comments»; docs/requirements.md, розділ 4.2
- Критерії: docs/requirements.md, US-07
- Сценарії: T11 валідний коментар і порожній текст; T12 коментар до невідомої та до закритої заявки

## D. Фільтри

- Код (app/): services.py, routes.py
- Тести (tests/): test_issues.py
- Читати: docs/api-contract.md, розділ «GET /issues»
- Критерії: docs/requirements.md, US-03
- Сценарії: T04 фільтр status і порожній результат; T05 фільтр priority і невідоме значення; T06 перетин двох фільтрів

## E. Рекомендація FR-08

- Код (app/): triage.py, providers.py, services.py, routes.py, schemas.py
- Тести (tests/): test_triage.py, test_triage_agent.py
- Читати: docs/api-contract.md, розділ «POST /issues/{id}/triage»; docs/requirements.md, розділ 10
- Критерії: docs/requirements.md, US-08
- Провайдер у тестах лише MockLLM; без мережі
