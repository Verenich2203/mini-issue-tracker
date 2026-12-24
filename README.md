# Mini Issue Tracker

Навчальний локальний REST-сервіс для обліку заявок. Наскрізний проєкт курсу «Штучний інтелект у програмній інженерії». Виконав: Веренич Г. Е., ПЗПІ-23-6.

## Встановлення

Перевірено на Python 3.12.16, macOS. Потрібен Python 3.11 або новіший.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows cmd: .venv\Scripts\activate.bat
python -m pip install -r requirements-lock.txt
```

## Запуск

```bash
python -m uvicorn app.main:app --host 127.0.0.1
```

Інтерактивна документація: http://127.0.0.1:8000/docs. База створюється у `data/app.db` і зберігається між запусками.

## Приклад

```bash
curl -X POST http://127.0.0.1:8000/issues -H 'Content-Type: application/json' \
  -d '{"title": "Кнопка Save не працює", "priority": "high"}'
curl -X PATCH http://127.0.0.1:8000/issues/1 -H 'Content-Type: application/json' -d '{"assignee_id": 2}'
curl 'http://127.0.0.1:8000/issues?status=OPEN&priority=high'
```

## Перевірки

```bash
python -m pytest -q
python -m ruff check app tests --select E4,E7,E9,F,I
```

Матриця мутацій ЛР3: `python scripts/mutation_matrix.py f025fbc` (потрібні гілки `lab03/m1`–`lab03/m3`).

Кожен тест працює з окремою тимчасовою базою і не торкається `data/app.db`.

## Рекомендації (FR-08)

`POST /issues/{id}/triage` повертає категорію, пріоритет і підсумок. Заявка не змінюється; рішення ухвалює людина. Мережа не потрібна.

```bash
python scripts/evaluate_triage.py     # 20 контрольних заявок, вставки A1-A4, пара «базовий / агент»
python scripts/demo_triage.py         # базовий алгоритм: успіх, пошкоджений JSON, тайм-аут
python scripts/demo_triage.py agent   # агент: обидва шляхи
```

| Налаштування | Значення |
|---|---|
| Провайдер, перший параметр `TriageService` | `None`: режим disabled, правила (типово); `MockLLM(...)`: тестовий двійник. Адаптера реальної моделі немає |
| Алгоритм, `algorithm` | `"base"` (типово) або `"agent"` |

Приклад: `create_app(db_path, triage=TriageService(MockLLM(...), algorithm="agent"))`. Сервер, запущений через Uvicorn, працює в режимі disabled.

**Правила категорії.** Бал картки дорівнює кількості слів заявки, що починаються з її ключових слів (`data/category_cards.json`). Перевірка йде по черзі: є збіг `account` → `account`; є збіг `other` (документація, побажання) → `other`; `backend` має не менше балів, ніж `frontend` → `backend`; є збіг `frontend` → `frontend`; інакше `other`.

**Правила пріоритету.** `high`: у тексті є втрата даних, порушення доступу або «всі користувачі» разом із «немає обхідного шляху». `low`: косметика, побажання або явна вказівка, що робота не порушена. Решта: `medium`. Слово «терміново» не враховується.

**Підсумок.** Перші речення опису, які вміщуються у 160 символів.

## Документи

| Документ | Зміст |
|---|---|
| [docs/requirements.md](docs/requirements.md) | вимоги, критерії, контракт даних і бізнес-правила |
| [docs/architecture.md](docs/architecture.md) | компоненти, сутності, ADR |
| [docs/api-contract.md](docs/api-contract.md) | маршрути, коди, приклади |
| [docs/traceability.csv](docs/traceability.csv) | вимога → критерій → маршрут → тест |
| [docs/ai-log.md](docs/ai-log.md) | журнал взаємодії з AI |
| [docs/lab-01.md](docs/lab-01.md), [docs/lab-02.md](docs/lab-02.md), [docs/lab-03.md](docs/lab-03.md), [docs/lab-04.md](docs/lab-04.md) | звіти |

## UX/UI-пакет

[ux-ui/](ux-ui/README.md) містить роботу практичного заняття: вибірку вимог, екрани, контракти, макет Figma і протокол перевірки. Пакет побудовано за іншою специфікацією (`SD_Spec.docx`), тому статуси й ролі в ньому відрізняються від сервісу.

## Skill

`.agents/skills/tracker-slice/` містить правила для AI-агента: один зріз, один обмежений diff. Claude Code шукає Skills у `.claude/skills/`, тому там лежить символьне посилання на ту саму теку. У Windows для нього потрібен `git config core.symlinks true` або звичайна копія теки.

## Обмеження

Сервіс локальний і навчальний. Автентифікації немає: `author_id` та `assignee_id` не підтверджують особу. Дані лише синтетичні. Не відкривайте сервіс у публічну мережу.
