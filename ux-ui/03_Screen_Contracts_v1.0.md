# 03. Screen Contracts v1.0

Основа: Input Pack v1.0, Decision Log, Screen Map v1.0.

## S-01. Authentication boundary

Показує назву застосунку і блок «Authentication entry: mechanism TBD». Полів і кнопок немає [D-02].

## S-02. Issues List

Дані рядка: ID, Title, Status, Priority; Assignee, якщо призначений, інакше порожньо. Відсутній priority: Not Set.

| C-ID | Контроль | Доступність | Результат | Джерело |
|---|---|---|---|---|
| C-01 | вкладка All Issues | завжди | S-02-A | AC-02.1, D-01 |
| C-02 | вкладка Important Issues | завжди | S-02-B за правилом Important | US-08, D-01 |
| C-03 | рядок заявки | завжди | S-03 цієї заявки | AC-02.3 |
| C-04 | кнопка Create Issue | завжди | M-01 | BR-02 |

Стани: S-02-A, S-02-B, S-02-C («No issues yet», C-04 доступна).

**Important** = priority у {High, Critical} **and** status ≠ Closed. High + Resolved входить; Critical + Closed не входить; Not Set не входить.

## M-01. Create Issue

| C-ID | Контроль | Обов'язковість | Результат | Джерело |
|---|---|---|---|---|
| C-05 | поле Title | так | порожнє: «Title is required» | AC-01.2, Gherkin |
| C-06 | поле Description | так | порожнє: «Description is required» | AC-01.3, Q-06 |
| C-07 | кнопка Create | немає | S-03 або помилки біля полів | AC-01.4 |
| C-08 | кнопка Cancel | немає | попередній S-02, заявки немає | D-01 |

Система задає сама: ID, Open, Not Set, Unassigned, author, Created at. У формі цих полів немає.

## S-03. Issue Details

Дані: ID, Title, Description, Status, Priority, Assignee (або Unassigned), Author, Created at; коментарі: текст, автор, дата й час.

| C-ID | Контроль | Доступний, якщо | Результат | Джерело |
|---|---|---|---|---|
| C-09 | Return to Issues List | завжди | попередній стан S-02 | D-07 |
| C-10 | Status + Apply | користувач є assignee і є дозволений наступний статус | новий статус на S-03 | AC-07.4, BR-08.1, D-06 |
| C-11 | Priority + Apply | Team Lead | новий priority на S-03 | BR-06, D-06 |
| C-12 | Assignee + Apply | Team Lead | новий assignee на S-03 | US-03, D-06 |
| C-13 | поле Comment | завжди | введений текст | AC-06.1 |
| C-14 | кнопка Add Comment | завжди | запис або помилка | AC-06.1–06.5 |

Apply неактивна, доки нове значення не вибрано. Список Status містить лише дозволені наступні статуси. Список Priority: Low, Normal, High, Critical. Список Assignee: Member A, Member B, Lead.

Стани коментаря: ready, validation, saved, save failed.

## Права

| Дія | Member, не assignee | Member, assignee | Lead, не assignee | Lead, assignee |
|---|---|---|---|---|
| View, create, comment | так | так | так | так |
| Assignee | ні | ні | так | так |
| Priority | ні | ні | так | так |
| Status | ні | за BR-08.1 | ні | за BR-08.1 |

Якщо assignee немає, status не змінює ніхто.

## Переходи статусу

| З \ До | Open | In Progress | Resolved | Closed |
|---|---|---|---|---|
| Open | поточний | так | ні | ні |
| In Progress | ні | поточний | так | ні |
| Resolved | ні | так | поточний | так |
| Closed | ні | ні | ні | поточний |

Закриття не блокує коментарі та priority: S1 такої заборони не містить (Q-05).

## Тести

| Тест | Контекст | Дія | Очікування | Чого не доводить |
|---|---|---|---|---|
| T-01 Create | Lead, S-02 | заповнити форму, Create | S-03: новий ID, Open, Not Set, Unassigned, author, час | збереження |
| T-02 Validation | Lead, M-01 | Create з порожніми полями | помилки біля полів, S-03 не відкрито | серверну перевірку |
| T-03 Assignment | Lead; Member | Lead вибирає Member B, Apply | assignee змінено; у Member контроль disabled | серверні права |
| T-04 Priority | Lead; Member | Lead вибирає High, Apply | рівно 4 рівні; у Member disabled | серверні права |
| T-05 Status | assignee | відкрити Status у кожному з 4 станів | лише переходи BR-08.1 | серверну перевірку |
| T-06 Lead restriction | Lead, чужа заявка | відкрити S-03 | Status disabled | серверні права |
| T-07 Comments | Lead, ISS-005 | порожній, заповнений, невдалий | помилка; запис; помилка без запису | збереження |
| T-08 Important | контрольні 8 заявок | вкладка Important | лише ISS-001, 002, 003, 007 | реальний запит |
| T-09 Navigation | обидва actors | рядок, Return, Cancel | попередня вкладка | історію браузера |
| T-10 Scope | усі кадри | огляд | немає видалення, вкладень, AI, історії, масових дій | немає |

## Що перевіряється де

- Макет: склад полів, підписи, видима доступність, стани.
- Прототип: маршрути, збереження вкладки, узгодженість даних між кадрами.
- Лише реалізація: автентифікація, права на сервері, збереження, час відповіді, HTTPS, резервні копії.
