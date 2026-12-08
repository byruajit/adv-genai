r"""Session 17 practice: after class, on your own. Three levels: easy, medium, hard.

First copy this file into your own folder (from adv-genai):
    copy starters\s17_practice.py mywork\s17_practice.py
Work in mywork\s17_practice.py. Then check it from the adv-genai folder:
    uv run pytest tests/test_s17_practice.py -k easy
    uv run pytest tests/test_s17_practice.py -k medium
    uv run pytest tests/test_s17_practice.py -k hard
    uv run pytest tests/test_s17_practice.py            all: 6 passed

No LLM and no server are needed: these are three small functions that read a score more closely.
In class, score() told you HOW MANY answers were wrong. These tell you WHERE they were wrong.

    cases   = [{"category": "Card", "urgency": "high"}, ...]      what a person decided (the golden set)
    answers = [{"category": "Card", "urgency": "low"}, ...]       what your API answered
An error reply looks like {"detail": "the LLM call failed"}: it has no "category" key.
"""


# ---- EASY ------------------------------------------------------------------
# percent(17, 20) gives 85.0 and percent(1, 3) gives 33.3 (one decimal place).
# New: when whole is 0, return 0.0 instead of crashing with ZeroDivisionError.
def percent(part, whole):
    pass


# ---- MEDIUM ----------------------------------------------------------------
# For every category in the cases, count how often the answer had the right category.
# Return a dict:  {"Card": [right, total], "Loan": [right, total], ...}
# Example: 5 Card cases, 4 answered "Card"  ->  "Card": [4, 5]
# An error reply counts in the total and not in right.   (hint: answer.get("category"))
def by_category(cases, answers):
    pass


# ---- HARD ------------------------------------------------------------------
# List the mistakes for one field. field is "category" or "urgency".
# Return a dict that counts every wrong pair as text:  {"high -> medium": 2, "low -> medium": 1}
# The left side is what the person decided, the right side is what the API answered.
# Right answers are not in the dict. An error reply is counted as  "high -> error".
def confusions(cases, answers, field):
    pass
