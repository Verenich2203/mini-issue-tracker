# API-контракт

Версія 1.2 (ЛР4: додано маршрут 10). Формат тіл: JSON, UTF-8. Правила полів, переходів і PATCH визначено в [requirements.md](requirements.md); тут є лише посилання на них.

## Спільне

**Issue** у відповідях: `id`, `title`, `description`, `status`, `priority`, `assignee_id`, `created_at` (D-01–D-07).
**Comment** у відповідях: `id`, `issue_id`, `author_id`, `text`, `created_at` (D-08–D-12).

| Код | Коли | Результат із каталогу |
|---|---|---|
| 200 | успішне читання або зміна, зокрема порожній список | O-01, O-05 |
| 201 | створено заявку або коментар | O-01 |
| 404 | заявки з таким `id` немає | O-02 |
| 409 | операція суперечить стану заявки | O-04 |
| 422 | вхід некоректний, зокрема невідомий користувач | O-03 |

Порядок перевірок: O-06. Параметр `{id}` є цілим числом від 1 до 2^63−1; інакше 422.

Форма помилок:

- 404 і 409: `{"detail": "<текст>"}`
- 422: `{"detail": [{"loc": ["body", "title"], "msg": "<текст>", "type": "<код>"}]}`

Перший елемент `loc` називає місце помилки: `body`, `query` або `path`. Наприклад, для `GET /issues?status=open` це `["query", "status"]`, а для `GET /issues/0` це `["path", "issue_id"]`.

## Маршрути

| № | Метод і шлях | Вхід | Успіх | Помилки | FR |
|---|---|---|---|---|---|
| 1 | `GET /health` | немає | 200 `{"status": "ok"}` | немає | NFR-01 |
| 2 | `GET /users` | немає | 200, масив `{id, name}` | немає | FR-05, FR-06 |
| 3 | `POST /issues` | body | 201, Issue | 422 | FR-01 |
| 4 | `GET /issues` | query | 200, масив Issue | 422 | FR-02 |
| 5 | `GET /issues/{id}` | path | 200, Issue | 404, 422 | FR-02 |
| 6 | `PATCH /issues/{id}` | path, body | 200, Issue | 404, 409, 422 | FR-03, FR-05 |
| 7 | `PATCH /issues/{id}/status` | path, body | 200, Issue | 404, 409, 422 | FR-04 |
| 8 | `POST /issues/{id}/comments` | path, body | 201, Comment | 404, 422 | FR-06 |
| 9 | `GET /issues/{id}/comments` | path | 200, масив Comment | 404, 422 | FR-06 |
| 10 | `POST /issues/{id}/triage` | path | 200, порада | 404, 422 | FR-08 |

## GET /users

```json
[{"id": 1, "name": "Agent A"}, {"id": 2, "name": "Agent B"}]
```

## POST /issues

Body: `title` (обов'язкове), `description`, `priority`. Інші поля дають 422 (D-15).

Запит:

```json
{"title": "  Кнопка Save не працює  ", "priority": "high"}
```

Відповідь 201:

```json
{"id": 1, "title": "Кнопка Save не працює", "description": "", "status": "OPEN",
 "priority": "high", "assignee_id": null, "created_at": "2026-12-24T09:00:00.000000Z"}
```

Приклад помилки: `{"title": "ab"}` → 422

```json
{"detail": [{"loc": ["body", "title"], "msg": "String should have at least 3 characters", "type": "string_too_short"}]}
```

## GET /issues

Query: `status`, `priority`; обидва необов'язкові, разом діють як AND. Порядок: R-02.

`GET /issues?status=OPEN&priority=high` → 200, масив Issue або `[]`. `GET /issues?status=open` → 422.

## GET /issues/{id}

`GET /issues/1` → 200, Issue. `GET /issues/999` → 404 `{"detail": "Заявку 999 не знайдено"}`.

## PATCH /issues/{id}

Body: щонайменше одне з полів `title`, `description`, `priority`, `assignee_id`. Поведінка: P-01–P-08. Для `CLOSED` діє S-04 → 409.

Запит `{"assignee_id": 2}` → 200, Issue з `"assignee_id": 2`, решта полів без змін.

Приклад помилки: `{"priority": "high", "assignee_id": 999}` → 422, пріоритет також не змінено

```json
{"detail": [{"loc": ["body", "assignee_id"], "msg": "Користувача 999 немає в довіднику", "type": "unknown_user"}]}
```

## PATCH /issues/{id}/status

Body: `status` (обов'язкове). Переходи: S-01–S-03.

Запит `{"status": "IN_PROGRESS"}` → 200, Issue з новим статусом.

Приклад помилки: `{"status": "OPEN"}` для закритої заявки → 409

```json
{"detail": "Перехід CLOSED → OPEN заборонено"}
```

## POST /issues/{id}/comments

Body: `author_id`, `text`, обидва обов'язкові.

Запит `{"author_id": 1, "text": "Відтворюється у Firefox"}` → 201

```json
{"id": 1, "issue_id": 1, "author_id": 1, "text": "Відтворюється у Firefox", "created_at": "2026-12-24T09:05:00.000000Z"}
```

Приклад помилки: `{"author_id": 1, "text": "   "}` → 422, `loc` = `["body", "text"]`.

## GET /issues/{id}/comments

→ 200, масив Comment у порядку R-02 або `[]`; для невідомої заявки 404.

## POST /issues/{id}/triage

Тіла немає. Заявка не змінюється. Правила: [requirements.md](requirements.md), розділ 10.

| Поле | Зміст |
|---|---|
| `issue_id` | ідентифікатор заявки |
| `suggestion` | `category`, `priority`, `summary` (T-03) |
| `source` | `llm`, `mock` або `rule_based`: звідки фінальна порада |
| `fallback_used`, `error_code` | `false` і `null` за успіху; `true` і `timeout`, `invalid_output`, `unavailable` або `disabled`, якщо пораду дали правила |
| `needs_review` | завжди `true` |
| `retrieved_card_ids` | картки, тексти яких передано провайдеру |
| `latency_ms` | час обробки, ≥ 0 |

Збій провайдера не є помилкою API: для наявної заявки відповідь завжди 200.

```json
{"issue_id": 1,
 "suggestion": {"category": "frontend", "priority": "low",
                "summary": "Після кліку на кнопку Help іконка зміщується на один піксель; усі дії працюють."},
 "source": "rule_based", "fallback_used": true, "error_code": "disabled",
 "needs_review": true, "retrieved_card_ids": [], "latency_ms": 0.21}
```
