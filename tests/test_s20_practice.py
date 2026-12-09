"""Session 20 practice checks. Run from the adv-genai folder:
    uv run pytest tests/test_s20_practice.py          all: 6 passed
    uv run pytest tests/test_s20_practice.py -k easy  one level at a time
The tests read YOUR file: mywork/s20_practice.py   (no LLM, no server and no key are needed)
First:  copy starters\\s20_practice.py mywork\\s20_practice.py
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

GET_LOAN = {"type": "function", "function": {"name": "get_loan", "description": "Look up a loan.",
            "parameters": {"type": "object", "properties": {"customer_id": {"type": "string"}}, "required": ["customer_id"]}}}
EMI = {"type": "function", "function": {"name": "emi", "description": "Calculate an EMI.",
       "parameters": {"type": "object", "properties": {"amount": {"type": "number"}, "annual_rate": {"type": "number"}, "years": {"type": "number"}},
                      "required": ["amount", "annual_rate", "years"]}}}


@pytest.fixture(scope="module")
def mine():
    path = ROOT / "mywork" / "s20_practice.py"
    if not path.exists():
        pytest.fail("mywork/s20_practice.py not found. Copy it first: "
                    "copy starters\\s20_practice.py mywork\\s20_practice.py")
    spec = importlib.util.spec_from_file_location("s20_practice", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_easy_the_names_of_the_tools(mine):
    assert mine.tool_names([GET_LOAN, EMI]) == ["get_loan", "emi"], "return the names in the order of the list"
    assert mine.tool_names([EMI]) == ["emi"]


def test_easy_no_tools_no_names(mine):
    assert mine.tool_names([]) == [], "an empty list of tools gives an empty list (not None)"


def test_medium_describe_builds_one_tool(mine):
    built = mine.describe("get_loan", "Look up a loan.", {"customer_id": "string"})
    assert built == GET_LOAN, f"got: {built}"


def test_medium_describe_with_three_parameters(mine):
    built = mine.describe("emi", "Calculate an EMI.", {"amount": "number", "annual_rate": "number", "years": "number"})
    assert built == EMI, f"got: {built}"
    assert built["function"]["parameters"]["required"] == ["amount", "annual_rate", "years"], "every parameter is required, in the order of the dict"


def test_hard_good_arguments_and_text_that_is_not_json(mine):
    assert mine.check_arguments(GET_LOAN, '{"customer_id": "C1001"}') == [], "good arguments: an empty list"
    assert mine.check_arguments(EMI, '{"amount": 1000000, "annual_rate": 8.5, "years": 5}') == [], "an int and a float are both numbers"
    assert mine.check_arguments(GET_LOAN, '{"customer_id": C1001') == ["arguments are not JSON"]


def test_hard_missing_unexpected_and_wrong_types(mine):
    assert mine.check_arguments(EMI, '{"amount": 1000000}') == ["missing: annual_rate", "missing: years"]
    assert mine.check_arguments(GET_LOAN, '{"customer_id": "C1001", "branch": "Pune"}') == ["not expected: branch"]
    assert mine.check_arguments(GET_LOAN, '{"customer_id": 1001}') == ["customer_id should be a string"]
    assert mine.check_arguments(EMI, '{"amount": "ten lakh", "annual_rate": 9, "years": true}') == ["amount should be a number", "years should be a number"], \
        'a string is not a number, and neither is true (in Python, True is an int: check for bool first)'
    assert mine.check_arguments(EMI, '{"amount": "1000000", "branch": "Pune"}') == ["missing: annual_rate", "missing: years", "amount should be a number", "not expected: branch"], \
        "first the missing ones, then the others in the order of the arguments"
