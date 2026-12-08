"""Session 17 checkpoint. Run from the adv-genai folder.

    uv run pytest tests/test_s17.py -k step3     only what you built in step 3
    uv run pytest tests/test_s17.py              everything: 11 passed

The tests read YOUR files in mywork: branch_api.py, eval_prompt.py, judge.py, golden.csv, judge_cases.csv
and the prompts folder. They use a pretend LLM and a pretend server, so they cost nothing and need no internet.
They check that your measuring tools COUNT correctly. The score of your prompt, only the real LLM can give.
"""
import os
import runpy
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

TEXT = "My debit card was charged twice for the same grocery bill on Saturday."
CASES = [
    {"id": "T1", "text": "case one, a card complaint", "category": "Card", "urgency": "high"},
    {"id": "T2", "text": "case two, a loan question", "category": "Loan", "urgency": "low"},
    {"id": "T3", "text": "case three, the app is down", "category": "Digital", "urgency": "medium"},
    {"id": "T4", "text": "case four, an account fee", "category": "Account", "urgency": "high"},
]
ANSWERS = [
    {"category": "Card", "urgency": "high"},          # both right
    {"category": "Loan", "urgency": "high"},          # category right, urgency wrong
    {"category": "Account", "urgency": "medium"},     # urgency right, category wrong
    {"detail": "the LLM call failed"},                # an error reply: not an answer at all
]


def behind(step):
    return f"Catch up: Copy-Item -Recurse -Force catchup\\s17\\step{step}\\* mywork\\"


def pretend_llm(content, calls):
    def create(**kwargs):
        calls.append([dict(m) for m in kwargs["messages"]])
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


@pytest.fixture(scope="module")
def api():
    if not (MYWORK / "branch_api.py").exists():
        pytest.fail("mywork/branch_api.py not found. " + behind(1))
    import branch_api
    return branch_api


@pytest.fixture(scope="module")
def ev():
    if not (MYWORK / "eval_prompt.py").exists():
        pytest.fail("mywork/eval_prompt.py not found. It is written in step 2. " + behind(2))
    import eval_prompt                      # importing must not call the server:  if __name__ == "__main__":
    return eval_prompt


@pytest.fixture(scope="module")
def jd():
    if not (MYWORK / "judge.py").exists():
        pytest.fail("mywork/judge.py not found. It is written in step 5. " + behind(5))
    if not (PROMPTS / "judge_v1.txt").exists():
        pytest.fail("mywork/prompts/judge_v1.txt not found (step 5). " + behind(5))
    import judge
    return judge


def test_step1_the_golden_set_is_in_mywork():
    path = MYWORK / "golden.csv"
    assert path.exists(), "mywork/golden.csv not found. Copy it: copy starters\\s17_golden.csv mywork\\golden.csv"
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0] == "id,text,category,urgency", "the first line of golden.csv should be: id,text,category,urgency"
    assert len(lines) >= 21, f"golden.csv should hold at least 20 cases, found {len(lines) - 1}"


def test_step1_the_api_says_which_prompt_it_uses(api):
    response = TestClient(api.app).get("/prompt")
    assert response.status_code == 200, f"GET /prompt answered {response.status_code}. It is added in step 1. " + behind(1)
    assert response.json() == {"file": Path(api.PROMPT_FILE).name}, \
        f'GET /prompt should return the file name of the prompt, like {{"file": "classify_v4.txt"}}; got {response.json()}'


def test_step2_score_gives_three_numbers(ev):
    result = ev.score(CASES[:3], ANSWERS[:3])
    assert (result["cases"], result["category"], result["urgency"], result["both"]) == (3, 2, 2, 1), \
        f"3 cases: category right twice, urgency right twice, both right once. Got {result}"


def test_step2_an_error_reply_is_counted_as_an_error(ev):
    result = ev.score(CASES, ANSWERS)
    assert result["errors"] == 1, f"a reply without a category is an error, not a wrong answer. Got {result}"
    assert (result["category"], result["urgency"], result["both"]) == (2, 2, 1), f"got {result}"


def test_step2_percent(ev):
    assert ev.percent(17, 20) == 85.0
    assert ev.percent(1, 3) == 33.3, "round the percentage to one decimal place"


def test_step3_every_run_is_saved_in_the_log(ev, monkeypatch, tmp_path):
    import httpx
    import time
    (tmp_path / "golden.csv").write_text(
        "id,text,category,urgency\nT1,case one about a card,Card,high\nT2,case two about a loan,Loan,low\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["eval_prompt.py"])          # from Session 18 on, eval_prompt.py reads sys.argv
    monkeypatch.setattr(time, "sleep", lambda seconds: None)
    monkeypatch.setattr(httpx, "get", lambda url, **kw: SimpleNamespace(json=lambda: {"file": "classify_v9.txt"}))
    monkeypatch.setattr(httpx, "post", lambda url, **kw: SimpleNamespace(json=lambda: {"category": "Card", "urgency": "high"}))
    for run in range(2):
        runpy.run_path(str(MYWORK / "eval_prompt.py"), run_name="__main__")
    log = tmp_path / "eval_log.csv"
    assert log.exists(), "a run should save its numbers in eval_log.csv (step 3). " + behind(3)
    lines = log.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 3, f"two runs should give a header and two rows (append, never overwrite); found {len(lines)} lines"
    for word in ("prompt", "cases_file", "both", "errors", "seconds_each"):
        assert word in lines[0], f'the log should have a column called "{word}"; the header is: {lines[0]}'
    assert "classify_v9.txt" in lines[1], "each row should say which prompt file was measured (ask GET /prompt)"


def test_step4_version_5_asks_for_reasoning_first():
    path = PROMPTS / "classify_v5.txt"
    assert path.exists(), "mywork/prompts/classify_v5.txt not found (step 4). " + behind(4)
    text = path.read_text(encoding="utf-8")
    assert '"reasoning"' in text, 'v5 should ask for a key called "reasoning"'
    assert text.index('"reasoning"') < text.index('"category"'), \
        'in v5 "reasoning" must come BEFORE "category": the model writes left to right, so it must reason first'
    v4 = (PROMPTS / "classify_v4.txt").read_text(encoding="utf-8")
    assert '"reasoning"' not in v4, "classify_v4.txt was changed. A new version never replaces an old one: v5 is a copy."


def test_step4_the_caller_still_gets_two_fields(api, monkeypatch):
    calls = []

    async def create(**kwargs):
        calls.append(kwargs)
        content = '{"reasoning": "Charged twice is money charged wrongly.", "category": "Card", "urgency": "high"}'
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    monkeypatch.setattr(api, "client", SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))))
    response = TestClient(api.app, raise_server_exceptions=False).post("/classify", json={"text": TEXT})
    assert response.status_code == 200, f"POST /classify answered {response.status_code}"
    assert response.json() == {"category": "Card", "urgency": "high"}, \
        f"the reasoning is for the model, not for the caller: the API should still return two fields. Got {response.json()}"


def test_step5_the_verdict_model(jd):
    from pydantic import ValidationError
    good = jd.Verdict(why="Money charged wrongly is high.", verdict="pass")
    assert good.verdict == "pass"
    with pytest.raises(ValidationError):
        jd.Verdict(why="not sure", verdict="maybe")


def test_step5_the_judge_sees_the_complaint_and_the_answer(jd, monkeypatch):
    calls = []
    monkeypatch.setattr(jd, "client", pretend_llm('{"why": "A question is low, not high.", "verdict": "fail"}', calls))
    result = jd.judge("I want to close my savings account. What should I do?", "Account", "high")
    assert result.verdict == "fail" and "low" in result.why
    system, user = calls[0][0], calls[0][1]
    assert system["role"] == "system" and system["content"] == (PROMPTS / "judge_v1.txt").read_text(encoding="utf-8"), \
        "the system message of the judge should be the text of prompts/judge_v1.txt"
    for piece in ("<complaint>", "I want to close my savings account", "</complaint>", "<answer>", "Account", "high", "</answer>"):
        assert piece in user["content"], f"the user message for the judge should contain {piece!r}"
    prompt = system["content"]
    assert '"why"' in prompt and '"verdict"' in prompt and prompt.index('"why"') < prompt.index('"verdict"'), \
        'judge_v1.txt should ask for "why" first and "verdict" second'


def test_step5_count_agree(jd):
    assert jd.count_agree(["pass", "fail", "pass", "fail"], ["pass", "pass", "pass", "fail"]) == 3
    path = MYWORK / "judge_cases.csv"
    assert path.exists(), "mywork/judge_cases.csv not found. Copy it: copy starters\\s17_judge_cases.csv mywork\\judge_cases.csv"
