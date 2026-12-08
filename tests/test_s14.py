"""Session 14 checkpoint. Run from the adv-genai folder.

    uv run pytest tests/test_s14.py -k step3     only what you built in step 3
    uv run pytest tests/test_s14.py              everything: 9 passed

The tests read YOUR files in mywork: branch_api.py, check_prompt.py and the prompts folder.
They use a pretend LLM, so they check how your prompt is BUILT (file, tags, examples).
How GOOD the prompt is, only your check_prompt.py score with the real LLM can tell you.
"""
import os
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

import pytest

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
MYWORK = ROOT / "mywork"
PROMPTS = MYWORK / "prompts"
sys.path.insert(0, str(MYWORK))
os.environ.setdefault("API_KEY", "not-a-real-key")

GOOD = '{"category": "Card", "urgency": "high"}'
TEXT = "My debit card was charged twice for the same grocery bill on Saturday."
LABELS = ["Card", "Loan", "Account", "Digital", "low", "medium", "high"]


def behind(step):
    return f"Catch up: Copy-Item -Recurse -Force catchup\\s14\\step{step}\\* mywork\\"


@pytest.fixture(scope="module")
def api():
    if not (MYWORK / "branch_api.py").exists():
        pytest.fail("mywork/branch_api.py not found. " + behind(1))
    import branch_api
    if not hasattr(branch_api, "PROMPT_FILE"):
        pytest.fail("there is no PROMPT_FILE in your branch_api.py. It is added in step 1. " + behind(1))
    return branch_api


def sent_to_llm(api, monkeypatch):
    """Send one complaint through POST /classify with a pretend LLM; return the messages it received."""
    calls = []

    async def create(**kwargs):
        calls.append([dict(m) for m in kwargs["messages"]])
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=GOOD))])

    monkeypatch.setattr(api, "client", SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))))
    response = TestClient(api.app, raise_server_exceptions=False).post("/classify", json={"text": TEXT})
    assert response.status_code == 200, f"POST /classify answered {response.status_code}"
    return calls[0]


def test_step1_the_prompt_lives_in_a_file(api):
    assert (PROMPTS / "classify_v1.txt").exists(), "mywork/prompts/classify_v1.txt not found (step 1)"
    assert Path(api.PROMPT_FILE).parent == PROMPTS, "PROMPT_FILE should point into the mywork/prompts folder"
    assert api.SYSTEM == Path(api.PROMPT_FILE).read_text(encoding="utf-8"), "SYSTEM should be the text read from PROMPT_FILE"


def test_step1_the_llm_receives_the_file_text(api, monkeypatch):
    messages = sent_to_llm(api, monkeypatch)
    assert messages[0]["role"] == "system"
    assert messages[0]["content"] == Path(api.PROMPT_FILE).read_text(encoding="utf-8"), \
        "the system message should be exactly the text of the prompt file"


def test_step2_the_check_counts_correct_answers():
    if not (MYWORK / "check_prompt.py").exists():
        pytest.fail("mywork/check_prompt.py not found. It is written in step 2. " + behind(2))
    import check_prompt                      # importing must not call the server:  if __name__ == "__main__":
    cases = [{"category": "Card", "urgency": "high"}, {"category": "Loan", "urgency": "low"}, {"category": "Digital", "urgency": "medium"}]
    answers = [{"category": "Card", "urgency": "high"}, {"category": "Loan", "urgency": "high"}, {"detail": "the LLM call failed"}]
    assert check_prompt.count_correct(cases, answers) == 1, \
        "count_correct should count an answer only when BOTH category and urgency match (and cope with an error reply)"


def test_step2_the_cases_file_is_in_mywork():
    path = MYWORK / "s14_cases.csv"
    assert path.exists(), "mywork/s14_cases.csv not found. Copy it: copy starters\\s14_cases.csv mywork\\s14_cases.csv"
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0] == "text,category,urgency" and len(lines) >= 9, "s14_cases.csv should have a header and 8 cases"


def test_step3_version_2_has_all_five_parts():
    path = PROMPTS / "classify_v2.txt"
    assert path.exists(), "mywork/prompts/classify_v2.txt not found (step 3). " + behind(3)
    text = path.read_text(encoding="utf-8")
    for label in LABELS:
        assert text.count(label) >= 2, f'"{label}" should appear at least twice in v2: once in its rule and once in the answer format'
    assert "JSON" in text, "v2 must still ask for JSON"
    assert (PROMPTS / "classify_v1.txt").exists(), "keep classify_v1.txt: a new version never replaces an old one"


def test_step4_the_complaint_is_wrapped_in_tags(api, monkeypatch):
    messages = sent_to_llm(api, monkeypatch)
    user = messages[1]["content"]
    assert user.startswith("<complaint>") and user.rstrip().endswith("</complaint>"), \
        f"the user message should be the complaint between <complaint> tags (step 4); got: {user[:60]!r}"
    assert TEXT in user


def test_step4_the_prompt_explains_the_tags(api):
    path = PROMPTS / "classify_v3.txt"
    assert path.exists(), "mywork/prompts/classify_v3.txt not found (step 4). " + behind(4)
    text = path.read_text(encoding="utf-8")
    assert "<complaint>" in text, "v3 should tell the model that the complaint is between <complaint> tags"
    assert "<complaint>" in api.SYSTEM, "branch_api.py should now use a prompt version that explains the tags (v3 or later)"


def test_step5_version_4_has_examples(api):
    path = PROMPTS / "classify_v4.txt"
    assert path.exists(), "mywork/prompts/classify_v4.txt not found (step 5). " + behind(5)
    text = path.read_text(encoding="utf-8")
    assert "<examples>" in text and "</examples>" in text, "put the examples between <examples> tags"
    assert text.count('"category"') >= 4, "v4 should hold at least three worked examples, each with its JSON answer"
    version = int(Path(api.PROMPT_FILE).stem.split("_v")[-1])        # classify_v4.txt -> 4
    assert version >= 4, "PROMPT_FILE should point to classify_v4.txt at the end (a later version, from Session 17 on, is fine)"


def test_step5_examples_are_not_the_test_cases():
    examples = (PROMPTS / "classify_v4.txt").read_text(encoding="utf-8")
    cases = (MYWORK / "s14_cases.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    for line in cases:
        sentence = line.strip('"').rsplit(",", 2)[0].strip('"')
        assert sentence not in examples, f"this test case is also an example in the prompt: {sentence[:50]!r}. Never test on your examples."
