## Результати перевірки

**AC-01.4** (ID, status=Open, created_at, author після створення) — **PASS**. S-03-created.jpg: ISS-009, Status = Open, Created at 2026-12-24 10:00, Author = Lead — все видно одночасно.

**AC-01.5** (priority не встановлено після створення) — **PASS**. Той самий кадр: Priority = Not Set.

**AC-07.1** (нова заявка має статус Open) — **PASS**. S-03-created.jpg: Status = Open (disabled, текст «Assign the issue before changing its status»).

**AC-04.1** (список Priority: Low, Normal, High, Critical) — **PASS**. S-03-priority-options.jpg: розкритий список містить рівно ці 4 пункти у цьому порядку.

**Unassigned у деталях** — **PASS**. Видно в S-03-created.jpg та S-03-assignee-options.jpg: Assignee = Unassigned.

**M-01 «Description missing»** — **PASS**. M-01-more.jpg, середня картка: Title заповнено, Description порожнє, під полем «! Description is required».

**M-01 «filled»** — **PASS**. Права картка: обидва поля заповнені, помилок немає.

## S-03-closed (окремо)

**Status після Closed**: значення «Closed» видиме, селектор і Apply неактивні, пояснення «Closed is the final status.» — відповідає таблиці переходів (Closed → Closed). **PASS** (видимий, коректно заблокований для подальшої зміни).

**Коментарі не заблоковано**: поле Comment і кнопка Add Comment активні (не сірі), наявний попередній коментар Member A. **PASS**.

Priority в цьому кадрі теж сіра, але з підписом «Only Team Lead can change this.» — це рольове обмеження (переглядає Member A), а не блокування через Closed, протиріччя немає.

## Нові невідповідності
Не виявлено.
