"""Session 17 practice checks. Run from the adv-genai folder:
    uv run pytest tests/test_s17_practice.py          all: 6 passed
    uv run pytest tests/test_s17_practice.py -k easy  one level at a time
The tests read YOUR file: mywork/s17_practice.py   (no LLM and no server are needed)
First:  copy starters\\s17_practice.py mywork\\s17_practice.py
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CASES = [
    {"category": "Card", "urgency": "high"},
    {"category": "Card", "urgency": "low"},
    {"category": "Loan", "urgency": "medium"},
    {"category": "Loan", "urgency": "high"},
    {"category": "Digital", "urgency": "high"},
]
ANSWERS = [
    {"category": "Card", "urgency": "medium"},
    {"category": "Digital", "urgency": "low"},
    {"category": "Loan", "urgency": "medium"},
    {"category": "Account", "urgency": "medium"},
    {"detail": "the LLM call failed"},
]


@pytest.fixture(scope="module")
def mine():
    path = ROOT / "mywork" / "s17_practice.py"
    if not path.exists():
        pytest.fail("mywork/s17_practice.py not found. Copy it first: "
                    "copy starters\\s17_practice.py mywork\\s17_practice.py")
    spec = importlib.util.spec_from_file_location("s17_practice", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_easy_percent_rounds_to_one_decimal(mine):
    assert mine.percent(17, 20) == 85.0
    assert mine.percent(1, 3) == 33.3


def test_easy_percent_of_nothing_is_zero(mine):
    assert mine.percent(0, 0) == 0.0, "when whole is 0, return 0.0 (an empty file must not crash the report)"


def test_medium_right_and_total_for_every_category(mine):
    table = mine.by_category(CASES, ANSWERS)
    assert table is not None, "by_category returns nothing yet"
    assert table["Card"] == [1, 2], f'2 Card cases, 1 answered Card: expected [1, 2], got {table.get("Card")}'
    assert table["Loan"] == [1, 2], f'got {table.get("Loan")}'


def test_medium_an_error_reply_counts_in_the_total(mine):
    table = mine.by_category(CASES, ANSWERS)
    assert table["Digital"] == [0, 1], f'the Digital case got an error reply: expected [0, 1], got {table.get("Digital")}'
    assert sorted(table) == ["Card", "Digital", "Loan"], "only categories that appear in the cases belong in the dict"


def test_hard_wrong_pairs_are_counted(mine):
    pairs = mine.confusions(CASES, ANSWERS, "urgency")
    assert pairs is not None, "confusions returns nothing yet"
    assert pairs.get("high -> medium") == 2, f'two high cases were answered medium; got {pairs}'
    assert "low -> low" not in pairs and "medium -> medium" not in pairs, "right answers do not belong in the dict"


def test_hard_errors_and_the_other_field(mine):
    assert mine.confusions(CASES, ANSWERS, "urgency").get("high -> error") == 1
    assert mine.confusions(CASES, ANSWERS, "category") == {"Card -> Digital": 1, "Loan -> Account": 1, "Digital -> error": 1}
