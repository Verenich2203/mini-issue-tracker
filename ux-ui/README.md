# Практичне заняття: UX/UI-пакет Mini Issue Tracker

Виконав: Веренич Г. Е., ПЗПІ-23-6, індивідуально. Дата: 24.12.2026.

Вхід: `SD_Spec.docx` (далі S1), наданий викладачем. Вихід: перевірений low-fidelity макет і клікабельний прототип для US-01–US-08.

| Документ | Зміст |
|---|---|
| [01_Input_Pack_v1.0.md](01_Input_Pack_v1.0.md) | вибірка вимог: 8 US, 33 AC, правила, Source Check |
| [Decision_Log.md](Decision_Log.md) | рішення D-01–D-08 і відкриті питання |
| [02_Screen_Map_v1.0.md](02_Screen_Map_v1.0.md) | екрани, стани, переходи, сценарії |
| [03_Screen_Contracts_v1.0.md](03_Screen_Contracts_v1.0.md) | контролі, права, статуси, тести T-01–T-10 |
| [traceability.csv](traceability.csv) | вимога → екран → контроль → тест → рівень доказу |
| [04_Plan_Review.md](04_Plan_Review.md) | перевірка плану до макетування |
| [05_Figma_Brief_v1.0.md](05_Figma_Brief_v1.0.md) | контракт для Figma |
| [06_Review_Report.md](06_Review_Report.md) | аудит макета, протокол прототипу, журнал дефектів і змін |
| [ai-interaction-log.md](ai-interaction-log.md) | журнал взаємодії з AI |
| [video-outline.md](video-outline.md) | план відео для захисту |
| [figma/](figma/) | скрипт збірки макета і скрипт перевірки переходів |
| [screens/](screens/) | знімки екранів фінальної версії |

Макет: https://www.figma.com/design/7P0y0QtDJX7br57rldLZva/Mini-Issue-Tracker-UX-UI

Прототип має дві точки старту: «Lead: create, assign, prioritize, comment» і «Member A: close ISS-003».

## Відмінність від лабораторних робіт

S1 і методички ЛР1–ЛР4 описують різні контракти одного продукту. Макет відповідає S1, код у `app/` відповідає методичкам лабораторних. Тому макет не є інтерфейсом до поточного REST-сервісу.

| | Макет (S1) | Сервіс (ЛР1–ЛР4) |
|---|---|---|
| Статуси | Open, In Progress, Resolved, Closed | `OPEN`, `IN_PROGRESS`, `CLOSED` |
| Пріоритети | Low, Normal, High, Critical | `low`, `medium`, `high` |
| Пріоритет після створення | Not Set | `medium`, якщо не задано інший |
| Ролі | Team Member, Team Lead | ролей немає |
