"""New-joiner catch-up 2 (Python, part 1). Run from the adv-genai folder.

    uv run pytest tests/test_nj2.py -k step1     one step at a time (step1 ... step7)
    uv run pytest tests/test_nj2.py              everything: 12 passed

The tests read YOUR files: mywork/nj2_counter.py and, in step 7, mywork/nj2_report.py.
They need no key and no internet.
"""
import ast
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

MYWORK = Path(__file__).resolve().parent.parent / "mywork"
COUNTER = MYWORK / "nj2_counter.py"
REPORT = MYWORK / "nj2_report.py"

RAVI = dict(name="Ravi", monthly_income=80000, existing_emi=10000, credit_score=720, requested_emi=15000)


def run_file(path, **env):
    """Run one of your files the way you do, and give back what it printed."""
    if not path.exists():
        pytest.fail(f"mywork/{path.name} not found. Create it in class, or copy it: "
                    f"README, New joiners: catch-up 2.")
    result = subprocess.run([sys.executable, str(path)], capture_output=True, text=True,
                            cwd=MYWORK, env={**os.environ, **env}, timeout=30)
    if result.returncode != 0:
        last = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "no message"
        pytest.fail(f"mywork/{path.name} stopped with an error. Run it yourself and read the last line: {last}")
    return result.stdout


def lines_of(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def counts_of(text):
    """The last printed line must be the dict of counts."""
    last = lines_of(text)[-1]
    try:
        counts = ast.literal_eval(last)
    except (ValueError, SyntaxError):
        pytest.fail(f"The last line printed should be the counts, like {{'approved': 1, ...}}. It was: {last}")
    assert isinstance(counts, dict), f"The last line printed should be a dict of counts. It was: {last}"
    return counts


@pytest.fixture(scope="module")
def counter():
    """Your nj2_counter.py, loaded so that the tests can call its functions."""
    if not COUNTER.exists():
        pytest.fail("mywork/nj2_counter.py not found.")
    spec = importlib.util.spec_from_file_location("nj2_counter_under_test", COUNTER)
    module = importlib.util.module_from_spec(spec)
    sys.modules["nj2_counter_under_test"] = module   # a dataclass needs to find its own module
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        pytest.fail(f"mywork/nj2_counter.py stopped with {type(e).__name__}: {e}")
    return module


def need(module, name, step):
    if not hasattr(module, name):
        pytest.fail(f"nj2_counter.py has nothing called {name} yet. It is written in step {step}.")
    return getattr(module, name)


def person(module, **changes):
    """Ravi's form with any boxes changed: a dict before step 6, an Applicant object after it."""
    form = {**RAVI, **changes}
    if hasattr(module, "Applicant"):
        return module.Applicant(**form)
    return form


def foir_of(module, customer):
    if hasattr(customer, "foir"):
        return customer.foir()
    return need(module, "foir", 4)(customer)


# ---- Step 1: values and names ----------------------------------------------

def test_step1_ravi_and_his_ratio_are_printed():
    out = run_file(COUNTER)
    assert any(line.startswith("Ravi: FOIR 0.31") for line in lines_of(out)), \
        "One printed line should start with  Ravi: FOIR 0.31  (25,000 of 80,000, shown with two decimals)"


# ---- Step 2: decisions ------------------------------------------------------

def test_step2_ravi_is_approved():
    out = run_file(COUNTER)
    assert "Ravi: FOIR 0.31, approved" in lines_of(out), \
        "Ravi has a score of 720 and a FOIR of 0.31, so his line is:  Ravi: FOIR 0.31, approved"


# ---- Step 3: dicts, a list and a loop --------------------------------------

def test_step3_every_customer_in_the_queue_gets_a_line():
    got = lines_of(run_file(COUNTER))
    for line in ["Ravi: FOIR 0.31, approved",
                 "Meera: FOIR 0.38, rejected: credit score below 650",
                 "Arjun: FOIR 0.75, rejected: FOIR above 0.5"]:
        assert line in got, f"This line is missing from what your file prints:  {line}"


def test_step3_the_counts_are_printed_last():
    counts = counts_of(run_file(COUNTER))
    assert counts.get("approved") == 1 and counts.get("rejected") == 2, \
        f"One customer is approved and two are rejected, but the counts were {counts}"


# ---- Step 4: functions ------------------------------------------------------

def test_step4_foir_gives_the_ratio_back(counter):
    got = foir_of(counter, person(counter))
    assert got is not None, "foir gave back None. Did you write print where return is needed?"
    assert got == pytest.approx(0.3125), f"Ravi: (10,000 + 15,000) / 80,000 is 0.3125, but foir gave {got}"


def test_step4_decide_gives_one_decision_as_text(counter):
    decide = need(counter, "decide", 4)
    assert decide(person(counter)) == "approved"
    assert decide(person(counter, credit_score=600)) == "rejected: credit score below 650"
    assert decide(person(counter, requested_emi=45000)) == "rejected: FOIR above 0.5"


def test_step4_the_limits_have_defaults_and_can_be_changed(counter):
    decide = need(counter, "decide", 4)
    assert decide(person(counter, credit_score=600), min_score=600) == "approved", \
        "decide(customer, min_score=600) must use 600 as the lowest score, not 650"
    assert decide(person(counter, requested_emi=45000), max_foir=0.8) == "approved", \
        "decide(customer, max_foir=0.8) must allow a FOIR of 0.69"
    assert decide(person(counter, credit_score=700), min_score=750) == "rejected: credit score below 750"


# ---- Step 5: errors ---------------------------------------------------------

def test_step5_a_wrong_form_is_refused_with_valueerror(counter):
    check_form = need(counter, "check_form", 5)
    decide = need(counter, "decide", 4)
    with pytest.raises(ValueError, match="monthly_income must be positive"):
        decide(person(counter, monthly_income=0))
    with pytest.raises(ValueError, match="credit_score must be between 300 and 900"):
        decide(person(counter, credit_score=950))
    assert check_form(person(counter)) is None, "check_form gives nothing back when the form is fine"


def test_step5_the_program_answers_zoya_and_carries_on():
    out = run_file(COUNTER)
    assert "Zoya: cannot process, monthly_income must be positive" in lines_of(out), \
        "Zoya's income is 0, so her line is:  Zoya: cannot process, monthly_income must be positive"
    counts = counts_of(out)
    assert counts == {"approved": 1, "rejected": 2, "invalid": 1}, f"The counts were {counts}"


# ---- Step 6: a class and its objects ---------------------------------------

def test_step6_an_applicant_object_has_named_boxes_and_a_method(counter):
    Applicant = need(counter, "Applicant", 6)
    a = Applicant("Kavya", 90000, 0, 780, 30000)
    assert (a.name, a.monthly_income, a.existing_emi, a.credit_score, a.requested_emi) == \
        ("Kavya", 90000, 0, 780, 30000), "the order is name, monthly_income, existing_emi, credit_score, requested_emi"
    assert hasattr(a, "foir"), "foir is now a method: it is written inside the class, with self"
    assert a.foir() == pytest.approx(30000 / 90000)
    b = Applicant(name="Arjun", monthly_income=60000, existing_emi=20000, credit_score=750, requested_emi=25000)
    assert (a.name, b.name) == ("Kavya", "Arjun"), "each object keeps its own values"
    assert need(counter, "decide", 4)(b) == "rejected: FOIR above 0.5", "decide must read the object with dots"


# ---- Step 7: two files, an import and a setting ----------------------------

def test_step7_the_report_imports_the_counter_without_running_its_queue():
    out = run_file(REPORT, MIN_CREDIT_SCORE="650")
    assert "Ravi" not in out, ("nj2_report.py printed Ravi's line. The loop in nj2_counter.py must sit under "
                               "if __name__ == \"__main__\":  so that an import does not run it")
    assert "Kavya: approved" in out
    assert "Ravi: FOIR 0.31, approved" in lines_of(run_file(COUNTER)), \
        "Running nj2_counter.py itself must still print the queue"


def test_step7_the_setting_changes_the_answer_without_a_change_of_code():
    out = run_file(REPORT, MIN_CREDIT_SCORE="800")
    assert "Kavya: rejected: credit score below 800" in out, \
        "With MIN_CREDIT_SCORE set to 800, Kavya (score 780) is rejected. Read the setting with os.getenv and int"
