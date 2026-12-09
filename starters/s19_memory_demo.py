r"""Session 19 demo: three kinds of memory, side by side, in YOUR endpoint. Run it from the adv-genai folder:

    uv run python starters\s19_memory_demo.py

The real LLM words its answers differently every time, so this demo puts a pretend LLM in place
of the real one in YOUR mywork\chat_api.py. Nothing is sent to the internet and no key is used.

The pretend LLM is honest in one important way: it knows ONLY what is in the messages it was sent.
    Asked about the loan, it looks for "32 lakh" and "5th" in the messages of that one call.
    Asked for a summary, it keeps the customer's facts if they are in the text it was given.
    Its "tokens" are the number of WORDS in the messages: a stand-in, so that you can compare.

The demo plays mywork\conversation.txt (or the starter copy) once for every kind of memory that
your chat_api.py has. Run it after step 2, after step 4 and after step 5, and watch the table grow.

A long conversation: add a number of turns, and the middle questions are repeated to fill it.

    uv run python starters\s19_memory_demo.py 40
"""
import os
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mywork"))
os.environ.setdefault("API_KEY", "not-a-real-key")

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from fastapi.testclient import TestClient

import chat_api

FACTS = ["Kavya Reddy", "32 lakh", "5th"]


async def create(**kwargs):
    messages = kwargs["messages"]
    everything = " ".join(m["content"] for m in messages)
    words = len(everything.split())
    question = messages[-1]["content"]
    if messages[0]["content"].startswith("Summarise"):
        known = [fact for fact in FACTS if fact in question]
        content = "The customer asked general banking questions."
        if len(known) == 3:
            content = "The customer is Kavya Reddy. She has a home loan of 32 lakh rupees; her EMI date is the 5th. She asked general banking questions."
    elif "my loan" in question:
        if "32 lakh" in everything and "5th" in everything:
            content = "Your home loan is 32 lakh rupees and your EMI date is the 5th of every month."
        else:
            content = "I am sorry, I do not have your loan details in this conversation."
    else:
        content = "Here is a short answer about: " + " ".join(question.split()[:6]) + " ..."
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content, tool_calls=None))], usage=SimpleNamespace(prompt_tokens=words))


chat_api.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))

path = ROOT / "mywork" / "conversation.txt"
if not path.exists():
    path = ROOT / "starters" / "s19_conversation.txt"
lines = path.read_text(encoding="utf-8").splitlines()
turns = int(sys.argv[1]) if len(sys.argv) > 1 else len(lines)
middle = lines[1:-1]
lines = [lines[0]] + [middle[i % len(middle)] for i in range(turns - 2)] + [lines[-1]]

modes = ["full"]
if hasattr(chat_api, "window"):
    modes.append("window")
if hasattr(chat_api, "fold"):
    modes.append("summary")
if not hasattr(chat_api, "sessions"):
    modes = ["no memory yet (step 1)"]

results = []
for mode in modes:
    chat_api.MEMORY = mode
    for name in ("sessions", "summaries"):
        if hasattr(chat_api, name):
            getattr(chat_api, name).clear()
    http = TestClient(chat_api.app)
    print(f"\nMEMORY = {mode}, {turns} turns")
    if turns <= 12:
        print("  turn  messages sent  words sent")
    total = 0
    for number, line in enumerate(lines, start=1):
        answer = http.post("/chat", json={"session_id": "demo", "message": line}).json()
        total += answer["prompt_tokens"]
        if turns <= 12:
            print(f"  {number:>4}  {answer['messages_sent']:>13}  {answer['prompt_tokens']:>10}")
    print(f"  the customer asks:  {lines[-1]}")
    print(f"  the model answers:  {answer['reply']}")
    results.append((mode, answer["messages_sent"], total, "yes" if "32 lakh" in answer["reply"] else "NO"))

print("\nmemory    sent on the last turn   words sent in total   still knows the loan?")
for mode, sent, total, knows in results:
    print(f"{mode[:8]:<9} {sent:>21}   {total:>19}   {knows}")
