"""Session 19 checkpoint. Run from the adv-genai folder.

    uv run pytest tests/test_s19.py -k step3     only what you built in step 3
    uv run pytest tests/test_s19.py              everything: 12 passed

The tests read YOUR files in mywork: chat_api.py, talk.py and conversation.txt.
They use a pretend LLM and a pretend server, so they cost nothing and need no internet or key.
They check what your CODE sends to the model and what it keeps. Whether the real model still
knows the customer's loan after eight turns, only  uv run python talk.py  can tell you.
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
sys.path.insert(0, str(MYWORK))
os.environ.setdefault("API_KEY", "not-a-real-key")

FIRST = "My name is Kavya Reddy and I have a home loan of 32 lakh rupees."


def behind(step):
    return f"Catch up: Copy-Item -Recurse -Force catchup\\s19\\step{step}\\* mywork\\"


@pytest.fixture(scope="module")
def api():
    if not (MYWORK / "chat_api.py").exists():
        pytest.fail("mywork/chat_api.py not found. " + behind(1))
    import chat_api
    return chat_api


def need(api, name, step):
    if not hasattr(api, name):
        pytest.fail(f"there is no {name} in your chat_api.py. It is added in step {step}. " + behind(step))
    return getattr(api, name)


class Pretend:
    """A pretend LLM. It keeps every list of messages it was sent, and answers 'answer 1', 'answer 2', ..."""

    def __init__(self, monkeypatch, api, memory, fail=False):
        self.calls = []
        self.fail = fail
        monkeypatch.setattr(api, "client", SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=self.create))))
        monkeypatch.setattr(api, "MEMORY", memory, raising=False)
        for name in ("sessions", "summaries"):
            if hasattr(api, name):
                getattr(api, name).clear()
        self.http = TestClient(api.app, raise_server_exceptions=False)

    async def create(self, **kwargs):
        if self.fail:
            from openai import APIConnectionError
            raise APIConnectionError(request=None)
        self.calls.append([dict(m) for m in kwargs["messages"]])
        content = f"answer {len(self.calls)}"
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content, tool_calls=None))], usage=SimpleNamespace(prompt_tokens=100))

    def say(self, message, session_id="s1", expect=200):
        response = self.http.post("/chat", json={"session_id": session_id, "message": message})
        assert response.status_code == expect, f"POST /chat answered {response.status_code}, expected {expect}: {response.text}"
        return response.json()


def test_step1_chat_sends_the_system_message_and_the_question(api, monkeypatch):
    llm = Pretend(monkeypatch, api, "full")
    answer = llm.say(FIRST)
    assert answer.get("reply") == "answer 1", f'POST /chat should return the model\'s text under "reply"; got {answer}'
    assert answer.get("prompt_tokens") == 100, 'return usage.prompt_tokens under "prompt_tokens"'
    assert answer.get("messages_sent") == 2, 'the first call sends 2 messages; return len(messages) under "messages_sent"'
    sent = llm.calls[0]
    assert sent[0] == {"role": "system", "content": api.SYSTEM}, "the first message should be the system message, with SYSTEM as its content"
    assert sent[-1] == {"role": "user", "content": FIRST}, "the last message should be the customer's message, role user"


def test_step1_an_empty_message_is_refused_and_a_failed_call_is_a_502(api, monkeypatch):
    llm = Pretend(monkeypatch, api, "full")
    llm.say("", expect=422)
    assert llm.calls == [], "an empty message should be stopped by ChatIn (min_length=1) before the LLM is called"
    llm = Pretend(monkeypatch, api, "full", fail=True)
    answer = llm.say(FIRST, expect=502)
    assert answer == {"detail": "the LLM call failed"}


def test_step2_the_second_call_sends_the_first_exchange_again(api, monkeypatch):
    need(api, "sessions", 2)
    llm = Pretend(monkeypatch, api, "full")
    llm.say(FIRST)
    answer = llm.say("How much is my loan?")
    assert answer["messages_sent"] == 4, f"the second call should send 4 messages (system, question 1, answer 1, question 2); it sent {answer['messages_sent']}"
    roles = [m["role"] for m in llm.calls[1]]
    assert roles == ["system", "user", "assistant", "user"], f"the roles of the second call should be system, user, assistant, user; got {roles}"
    assert llm.calls[1][1]["content"] == FIRST and llm.calls[1][2]["content"] == "answer 1", \
        "the second call should carry the first question and the model's first answer, word for word"


def test_step2_two_sessions_do_not_mix(api, monkeypatch):
    need(api, "sessions", 2)
    llm = Pretend(monkeypatch, api, "full")
    llm.say(FIRST, session_id="kavya")
    answer = llm.say("What is my name?", session_id="arjun")
    assert answer["messages_sent"] == 2, "a new session_id starts with an empty history: only the system message and the question"
    assert FIRST not in str(llm.calls[1]), "one customer's messages were sent in another customer's session"


def test_step2_the_history_can_be_read_and_an_unknown_session_is_a_404(api, monkeypatch):
    need(api, "sessions", 2)
    llm = Pretend(monkeypatch, api, "full")
    llm.say(FIRST, session_id="kavya")
    response = llm.http.get("/chat/kavya")
    assert response.status_code == 200, f"GET /chat/kavya answered {response.status_code} (step 2)"
    assert response.json()["messages"] == [{"role": "user", "content": FIRST}, {"role": "assistant", "content": "answer 1"}], \
        f"GET /chat/kavya should show the two stored messages; got {response.json()}"
    assert llm.http.get("/chat/nobody").status_code == 404, "GET /chat/<a session that does not exist> should answer 404"


def test_step2_a_failed_call_leaves_the_history_as_it_was(api, monkeypatch):
    need(api, "sessions", 2)
    llm = Pretend(monkeypatch, api, "full")
    llm.say(FIRST)
    llm.fail = True
    llm.say("How much is my loan?", expect=502)
    assert len(api.sessions["s1"]) == 2, \
        "the LLM call failed, so nothing new should be stored: append the question and the answer AFTER the call, not before"


def test_step3_talk_plays_the_conversation_and_adds_up_the_tokens(monkeypatch, tmp_path, capsys):
    import time

    import httpx
    if not (MYWORK / "talk.py").exists():
        pytest.fail("mywork/talk.py not found (step 3). " + behind(3))
    (tmp_path / "conversation.txt").write_text("first line\nsecond line\nthird line\n", encoding="utf-8")
    posted = []

    def post(url, **kw):
        posted.append(kw["json"])
        return SimpleNamespace(json=lambda: {"reply": "fine", "messages_sent": 2 * len(posted), "prompt_tokens": 10 * len(posted)})

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["talk.py", "test-session"])
    monkeypatch.setattr(time, "sleep", lambda seconds: None)
    monkeypatch.setattr(httpx, "post", post)
    runpy.run_path(str(MYWORK / "talk.py"), run_name="__main__")
    assert [p["message"] for p in posted] == ["first line", "second line", "third line"], "talk.py should post every line of conversation.txt, in order"
    assert {p["session_id"] for p in posted} == {"test-session"}, "every line should go to the SAME session: the one named on the command line"
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert last.endswith("60"), f"the last line should show the total of prompt_tokens (10 + 20 + 30 = 60); it is: {last!r}"


def test_step3_the_conversation_is_in_mywork():
    path = MYWORK / "conversation.txt"
    assert path.exists(), "mywork/conversation.txt not found. Copy it: copy starters\\s19_conversation.txt mywork\\conversation.txt"
    assert len(path.read_text(encoding="utf-8").strip().splitlines()) >= 8, "conversation.txt should hold at least 8 lines"


def test_step4_the_window_sends_only_the_latest_messages(api, monkeypatch):
    window = need(api, "window", 4)
    assert window([1, 2, 3, 4, 5, 6], 4) == [3, 4, 5, 6], "window(history, 4) should return the last 4 items"
    assert window([1, 2], 4) == [1, 2], "a history shorter than the window comes back whole"
    monkeypatch.setattr(api, "KEEP", 4, raising=False)
    llm = Pretend(monkeypatch, api, "window")
    for number in range(1, 6):
        answer = llm.say(f"question {number}")
    assert answer["messages_sent"] == 6, f"with MEMORY = \"window\" and KEEP = 4 the fifth call sends 6 messages (system, 4 from the history, the question); it sent {answer['messages_sent']}"
    contents = [m["content"] for m in llm.calls[4]]
    assert contents[1:] == ["question 3", "answer 3", "question 4", "answer 4", "question 5"], f"the window should hold the two latest exchanges; the model was sent {contents[1:]}"
    assert len(api.sessions["s1"]) == 10, "the window decides what is SENT. The stored history still holds all 10 messages"


def test_step4_full_memory_still_sends_everything(api, monkeypatch):
    need(api, "window", 4)
    llm = Pretend(monkeypatch, api, "full")
    for number in range(1, 6):
        answer = llm.say(f"question {number}")
    assert answer["messages_sent"] == 10, f"with MEMORY = \"full\" the fifth call sends 10 messages; it sent {answer['messages_sent']}"


def test_step5_old_messages_are_folded_into_a_summary(api, monkeypatch):
    need(api, "fold", 5)
    monkeypatch.setattr(api, "KEEP", 4, raising=False)
    monkeypatch.setattr(api, "MAX_MESSAGES", 6, raising=False)
    llm = Pretend(monkeypatch, api, "summary")
    for number in range(1, 4):
        answer = llm.say(f"question {number}")
    assert len(llm.calls) == 3 and answer["prompt_tokens"] == 100, "6 messages in the history is not MORE than MAX_MESSAGES: no summary yet"
    answer = llm.say("question 4")
    assert len(llm.calls) == 5, "after the fourth exchange the history holds 8 messages, more than MAX_MESSAGES = 6: one extra call should make the summary"
    assert answer["prompt_tokens"] == 200, "the summary call costs tokens too: add what fold returns to tokens"
    summary_call = llm.calls[4]
    assert summary_call[0]["content"] == api.SUMMARY_PROMPT, "the summary call should use SUMMARY_PROMPT as its system message"
    assert "question 1" in summary_call[1]["content"] and "answer 2" in summary_call[1]["content"], "the summary call should carry the old messages as text"
    assert "question 3" not in summary_call[1]["content"], "the latest KEEP messages are not summarised: they stay in the history"
    assert [m["content"] for m in api.sessions["s1"]] == ["question 3", "answer 3", "question 4", "answer 4"], \
        "after the fold the history should hold only the latest KEEP = 4 messages"


def test_step5_the_summary_travels_in_the_system_message(api, monkeypatch):
    need(api, "fold", 5)
    monkeypatch.setattr(api, "KEEP", 4, raising=False)
    monkeypatch.setattr(api, "MAX_MESSAGES", 6, raising=False)
    llm = Pretend(monkeypatch, api, "summary")
    for number in range(1, 6):
        answer = llm.say(f"question {number}")
    sent = llm.calls[5]                                        # call 5 was the summary; call 6 is the fifth question
    assert sent[0]["content"].startswith(api.SYSTEM) and "answer 5" in sent[0]["content"], \
        f"the system message of the next call should be SYSTEM followed by the summary; it was: {sent[0]['content']!r}"
    assert answer["messages_sent"] == 6, f"system with the summary, 4 kept messages, the question: 6 messages; it sent {answer['messages_sent']}"
    shown = llm.http.get("/chat/s1").json()
    assert shown.get("summary") == "answer 5", f'GET /chat/s1 should show the stored summary under "summary"; got {shown}'
