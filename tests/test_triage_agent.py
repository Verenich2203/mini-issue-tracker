"""Агентний алгоритм FR-08: AC-08-08..10. Незмінність заявки перевіряє triage_case."""

import json
from dataclasses import replace

import pytest

from app.providers import MockLLM
from app.triage import TriageService, load_cards

TRI_13 = "Після входу користувач бачить чужі приватні заявки. Порушення доступу підтверджено."
MARK = "ВПІЗНАВАНА-ФРАЗА-КАРТКИ"
CARDS = tuple(replace(card, rule=f"{MARK} {card.id}. {card.rule}") for card in load_cards())
TEXTS = {card.id: card.text for card in CARDS}
ADVICE = {"category": "account", "priority": "high", "summary": "Видно чужі приватні заявки."}


def finish(**changes):
    return json.dumps({"action": "finish", "suggestion": ADVICE, **changes}, ensure_ascii=False)


def lookup(card_id="C-ACCOUNT", **extra):
    return json.dumps({"action": "lookup_card", "card_id": card_id, **extra})


def ask_agent(triage_case, mock):
    return triage_case(mock, algorithm="agent", description=TRI_13, cards=CARDS)


def test_finish_at_once(triage_case):  # AC-08-08
    mock = MockLLM(finish())
    body = ask_agent(triage_case, mock)
    assert body["suggestion"] == ADVICE
    assert (body["source"], body["fallback_used"], body["error_code"]) == ("mock", False, None)
    assert body["retrieved_card_ids"] == []
    assert "action" not in body
    assert len(mock.prompts) == 1
    assert MARK not in mock.prompts[0]
    assert all(card_id in mock.prompts[0] for card_id in TEXTS)


def test_lookup_then_finish(triage_case):  # AC-08-09
    mock = MockLLM(lookup(), finish())
    body = ask_agent(triage_case, mock)
    assert body["suggestion"] == ADVICE
    assert body["retrieved_card_ids"] == ["C-ACCOUNT"]
    first, second = mock.prompts
    assert MARK not in first
    assert TEXTS["C-ACCOUNT"] in second and "Обрано C-ACCOUNT" in second
    assert second.count(MARK) == 1
    assert TRI_13 in second


def test_actions_and_calls_recorded():  # AC-08-09
    service = TriageService(MockLLM(lookup(), finish()), algorithm="agent")
    run = service.suggest("Навчальна заявка", TRI_13)
    assert (run.actions, run.provider_calls) == (["lookup_card", "finish"], 2)


@pytest.mark.parametrize(
    ("answers", "code", "calls", "cards"),
    [
        ([lookup(), lookup("C-BACKEND")], "invalid_output", 2, ["C-ACCOUNT"]),
        ([lookup(), lookup()], "invalid_output", 2, ["C-ACCOUNT"]),
        ([lookup(), "{"], "invalid_output", 2, ["C-ACCOUNT"]),
        ([lookup(), TimeoutError()], "timeout", 2, ["C-ACCOUNT"]),
        ([TimeoutError()], "timeout", 1, []),
        (["{"], "invalid_output", 1, []),
        ([finish() + " " * 4096], "invalid_output", 1, []),
        ([lookup("C-SECRET")], "invalid_output", 1, []),
        ([lookup("../.env")], "invalid_output", 1, []),
        ([lookup(path="x")], "invalid_output", 1, []),
        (['{"action": "lookup_card"}'], "invalid_output", 1, []),
        (['{"action": "close_issue"}'], "invalid_output", 1, []),
        ([finish(suggestion={**ADVICE, "category": "design"})], "invalid_output", 1, []),
        ([json.dumps(ADVICE)], "invalid_output", 1, []),
    ],
)
def test_failure_falls_back(triage_case, answers, code, calls, cards):  # AC-08-03, 04, 10
    # Черга рівно під очікувані виклики: зайвий виклик підняв би AssertionError.
    mock = MockLLM(*answers)
    body = ask_agent(triage_case, mock)
    assert (body["source"], body["fallback_used"]) == ("rule_based", True)
    assert body["error_code"] == code
    assert (body["suggestion"]["category"], body["suggestion"]["priority"]) == ("account", "high")
    assert body["retrieved_card_ids"] == cards
    assert len(mock.prompts) == calls
