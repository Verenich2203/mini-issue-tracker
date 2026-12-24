# Аудит макета Mini Issue Tracker — за видимими доказами

## 0. Інвентар зображень

| Файл | Видимий Screen ID | Текст читається |
|---|---|---|
| S-02-A.jpg | «S-02-A All Issues» | Так |
| S-02-B.jpg | «S-02-B Important Issues» | Так |
| S-02-C.jpg | «S-02-C Empty» (+ бліда частина S-03 ISS-003 збоку) | Так |
| M-01.jpg | верхній підпис кадру обрізаний («…tates»); підписи карток «Create Issue», «/ both fields missing», «/ Title missing» читаються | Так, окрім обрізаного заголовка кадру |
| S-03-lead.jpg | «S-03 Issue Details ISS-003» | Так |
| S-03-member.jpg | підпис кадру відсутній у кадрі | Так (контент), ID кадру не підписано |
| REF-01-roles.jpg | підпису «REF-01» в цьому кропі нема, лише заголовки секцій | Так |
| REF-01-tables.jpg | те саме | Так |
| REF-01-comments.jpg | те саме, внизу мітка «Local components» | Так |
| prototype-create.jpg | підпису кадру нема (сірий фон, контекст — вкладка Important Issues) | Так |

M-01.jpg фізично 1568×767, як і решта, але праворуч видно обрізаний текст («r other issues») — кадр M-01 ширший за кадр знімка; частина станів не потрапила у знімок.

## Частина A — 33 AC

| AC | Результат | Доказ |
|---|---|---|
| 01.1 | PASS | M-01 порожня форма; prototype-create.jpg — заповнена |
| 01.2 | PASS | «! Title is required» у двох станах M-01 |
| 01.3 | PASS | «! Description is required» у стані «both fields missing» |
| 01.4 | NOT VERIFIABLE | Немає кадру результату після Create |
| 01.5 | NOT VERIFIABLE | Те саме |
| 02.1 | PASS | S-02-A список |
| 02.2 | PASS | Колонки ID/Title/Status/Priority/Assignee; порожньо для ISS-005/006 |
| 02.3 | PASS | Підкреслені Title + цільовий S-03 показано |
| 02.4 | PASS | S-03-lead: усі поля присутні (варіант Unassigned на S-03 не показано) |
| 02.5 | PASS | S-02-C «No issues yet» |
| US-03.1 | PASS | Один Assignee-дропдаун |
| US-03.2 | PASS | Опції лише Member A/B/Lead |
| US-03.3 | PASS (рівень UI) | disabled + підпис «Only Team Lead…» у Member/S-03-member |
| US-03.4 | PASS | Assignee «Member A» на S-03 |
| 04.1 | PARTIAL | Значення Low/Normal/High/Critical/Not Set видно в даних рядків, але розгорнутий список Priority ніде не показано |
| 04.2 | PASS (рівень UI) | disabled з підписом для Member; enabled для Lead |
| 05.1 | PASS | Status у списку й деталях |
| 05.2 | PASS | S-03 Status |
| 05.3 | PASS | S-02 Status |
| 06.1 | PASS | «! Comment text is required», запис не додано |
| 06.2 | PARTIAL | Показ є; збереження статичний кадр не доводить |
| 06.3 | PARTIAL | Те саме |
| 06.4 | PARTIAL | Те саме |
| 06.5 | PASS | «Save failed» — текст лишився, «No comments yet» не змінилось |
| 07.1 | NOT VERIFIABLE | Немає кадру новоствореної заявки |
| 07.2 | PASS | «All four statuses» показує Open/In Progress/Resolved/Closed |
| 07.3 | PARTIAL | Показ переходу є; «наступний перегляд» не доведений |
| 07.4 | PASS (рівень UI) | disabled + підпис для не-assignee Lead/Member |
| 07.5 | PASS | Розгорнуті списки лише з дозволеними переходами |
| 08.1 | PASS | ISS-002/003 (High) в Important |
| 08.2 | PASS | ISS-001/007 (Critical) в Important |
| 08.3 | PASS | ISS-005 (Normal) виключено, підпис «Priority is below High» |
| 08.4 | PASS | ISS-004 (Closed) виключено, підпис «Closed is always excluded» |

Права/переходи/Important/Not Set/коментарі/порожній стан перевірено видимими доказами. Зайвих функцій (видалення, вкладення, пошук, сортування, масові дії, іконки) на жодному кадрі не виявлено.

## Частина B — UX-проблеми (доказові)

1. Жодне зображення не показує результат успішного Create (нова заявка з Open/Not Set/Unassigned) — ключовий доказ US-01/US-07 відсутній.
2. Priority ніде не показано розгорнутим; перевірити «рівно 4 рівні» неможливо, лише за рядками списку.
3. S-03 ніколи не показаний для заявки без assignee — рендер «Unassigned» у деталях не підтверджено.
4. D-09/D-10 мають статус PROPOSED, але вже повністю реалізовані на кількох кадрах (S-03-lead, S-03-member, REF-01-comments) без формального затвердження.
5. M-01 заявляє «five states», у власному кадрі видно лише 3; стан «filled» знайдено випадково в іншому файлі, стан «Description missing» відсутній узагалі.

## Частина C

| ID | Severity | Location | Source | Evidence | Minimal correction |
|---|---|---|---|---|---|
| DEF-01 | Major | M-01 / результат Create | AC-01.4, AC-01.5, AC-07.1, T-01 | Немає кадру S-03 після Create | Додати один кадр: S-03 одразу після Create з ID/Open/Not Set/Unassigned/author/created_at |
| DEF-02 | Minor | S-03 Priority | AC-04.1, T-04 | Розгорнутий список Priority відсутній у всіх 9 файлах | Додати один кадр із розгорнутим Priority-списком |
| DEF-03 | Minor | S-03 Assignee | AC-02.4, D-04 | Усі S-03 показують призначену заявку | Додати кадр S-03 для заявки без assignee («Unassigned») |
| DEF-04 | Minor | S-03-lead, S-03-member, REF-01-comments | Decision_Log D-09/D-10 = PROPOSED | Підписи-пояснення й збереження тексту коментаря вже на кадрах | Погодити D-09/D-10 окремо або прибрати з кадрів до погодження |
| DEF-05 | Major | M-01.jpg | Заголовок «five states» на кадрі | Видно 3 з 5 станів; «filled» лише в іншому файлі, «Description missing» відсутній | Перезняти кадр M-01 цілком, усі 5 станів в один знімок |

## Підсумок

**UI design coverage**: усі 33 AC мають хоч якийсь видимий доказ; 23 PASS, 5 PARTIAL, 3 NOT VERIFIABLE, 2 PASS з явною поміткою «рівень UI, не сервер» для прав доступу. Scope-винятки дотримано.

**Prototype evidence**: наданий набір — статичні кадри, не клікабельний прототип; маршрути (C-01–C-14) із 03_Screen_Contracts самими знімками не простежені, окрім одного кадру модалки поверх Important Issues.

**Implementation tests outstanding**: автентифікація, серверні права (Assignee/Priority/Status), фактичне збереження коментарів і статусів, час відповіді, HTTPS, резервні копії — жодне не доводиться макетом і підлягає перевірці лише в реалізації (T-01–T-10 цього вимагають явно).
