"""Демонстрація FR-08 без мережі, на тимчасовій базі.

python scripts/demo_triage.py          базовий алгоритм: успіх, пошкоджений JSON, тайм-аут
python scripts/demo_triage.py agent    агент: негайний finish і lookup_card -> finish
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import create_app  # noqa: E402
from app.providers import MockLLM  # noqa: E402
from app.triage import TriageService  # noqa: E402

TRI_03 = "Колір рамки кнопки відрізняється від макета. Кнопка та всі інші функції працюють."
TRI_13 = (
    "Після входу користувач бачить чужі приватні заявки."
    " Порушення розмежування доступу підтверджено."
)
LOW = '{"category":"frontend","priority":"low","summary":"Колір рамки не як у макеті."}'
HIGH = '{"category":"account","priority":"high","summary":"Видно чужі приватні заявки."}'
SCENARIOS = {
    "base": [
        ("правильна відповідь", TRI_03, [LOW]),
        ("пошкоджений JSON", TRI_03, ["{"]),
        ("тайм-аут", TRI_03, [TimeoutError()]),
    ],
    "agent": [
        ("негайний finish", TRI_03, [f'{{"action":"finish","suggestion":{LOW}}}']),
        (
            "lookup_card, потім finish",
            TRI_13,
            [
                '{"action":"lookup_card","card_id":"C-ACCOUNT"}',
                f'{{"action":"finish","suggestion":{HIGH}}}',
            ],
        ),
    ],
}


def main() -> None:
    algorithm = sys.argv[1] if len(sys.argv) > 1 else "base"
    for name, description, answers in SCENARIOS[algorithm]:
        mock = MockLLM(*answers)
        triage = TriageService(mock, algorithm=algorithm)
        with tempfile.TemporaryDirectory() as folder:
            with TestClient(create_app(Path(folder) / "demo.db", triage=triage)) as client:
                body = {"title": "Навчальна заявка", "description": description}
                client.post("/issues", json=body)
                client.post("/issues/1/comments", json={"author_id": 1, "text": "Коментар"})
                before = client.get("/issues/1").json(), client.get("/issues/1/comments").json()
                result = client.post("/issues/1/triage").json()
                after = client.get("/issues/1").json(), client.get("/issues/1/comments").json()
        print(f"\n=== {algorithm}: {name}")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print("викликів провайдера:", len(mock.prompts))
        print("заявка й коментарі без змін:", before == after)


if __name__ == "__main__":
    main()
