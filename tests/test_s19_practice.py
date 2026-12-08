"""Session 19 practice checks. Run from the adv-genai folder:
    uv run pytest tests/test_s19_practice.py          all: 6 passed
    uv run pytest tests/test_s19_practice.py -k easy  one level at a time
The tests read YOUR file: mywork/s19_practice.py   (no LLM, no server and no key are needed)
First:  copy starters\\s19_practice.py mywork\\s19_practice.py
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def message(role, content):
    return {"role": role, "content": content}


HISTORY = [
    message("user", "My name is Kavya Reddy"),                          # 5 words
    message("assistant", "Welcome to Setu Bank, Kavya"),                # 5 words
    message("user", "What is a fixed deposit"),                         # 5 words
    message("assistant", "Money kept for a fixed time at a fixed rate"),   # 10 words
    message("user", "Thank you"),                                       # 2 words
    message("assistant", "You are welcome"),                            # 3 words
]


@pytest.fixture(scope="module")
def mine():
    path = ROOT / "mywork" / "s19_practice.py"
    if not path.exists():
        pytest.fail("mywork/s19_practice.py not found. Copy it first: "
                    "copy starters\\s19_practice.py mywork\\s19_practice.py")
    spec = importlib.util.spec_from_file_location("s19_practice", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_easy_the_last_exchanges(mine):
    assert mine.last_exchanges(HISTORY, 2) == HISTORY[2:], "2 exchanges are the last 4 messages"
    assert mine.last_exchanges(HISTORY, 1) == HISTORY[4:], "1 exchange is the last 2 messages"
    assert mine.last_exchanges(HISTORY, 10) == HISTORY, "more exchanges than there are: the whole history"


def test_easy_zero_exchanges_is_an_empty_list(mine):
    assert mine.last_exchanges(HISTORY, 0) == [], "history[-0:] is the whole list; for 0 exchanges return []"


def test_medium_a_transcript_a_person_can_read(mine):
    text = mine.transcript(HISTORY[:4])
    assert text == ("Customer: My name is Kavya Reddy\nBank: Welcome to Setu Bank, Kavya\n"
                    "Customer: What is a fixed deposit\nBank: Money kept for a fixed time at a fixed rate"), f"got: {text!r}"


def test_medium_an_empty_history_gives_an_empty_string(mine):
    assert mine.transcript([]) == "", 'no messages: return "" (not None)'


def test_hard_the_latest_exchanges_that_fit(mine):
    assert mine.fit_budget(HISTORY, 20) == HISTORY[2:], "the last exchange has 5 words, the one before 15: both fit in 20"
    assert mine.fit_budget(HISTORY, 19) == HISTORY[4:], "5 + 15 = 20 words do not fit in 19: keep only the last exchange"
    assert mine.fit_budget(HISTORY, 1000) == HISTORY, "a large budget keeps everything"
    assert len(HISTORY) == 6, "do not change the history you were given: return a new list"


def test_hard_the_newest_exchange_is_always_kept_and_nothing_is_skipped(mine):
    assert mine.fit_budget(HISTORY, 2) == HISTORY[4:], "the newest exchange is kept even when it is over the budget on its own"
    long_middle = HISTORY[:2] + [message("user", "word " * 50), message("assistant", "ok")] + HISTORY[4:]
    assert mine.fit_budget(long_middle, 20) == long_middle[4:], \
        "the middle exchange does not fit, so stop there: do not jump over it to an older, shorter one"
