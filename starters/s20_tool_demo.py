r"""Session 20 demo: one tool round trip, call by call, in YOUR endpoint. Run it from the adv-genai folder:

    uv run python starters\s20_tool_demo.py

The real LLM words its answers differently every time, so this demo puts a pretend LLM in place
of the real one in YOUR mywork\chat_api.py. Nothing is sent to the internet and no key is used.

The pretend LLM follows three fixed rules, so that you can see what YOUR code does with each case:
    1. It may ask for a tool ONLY if that tool is in the tools it was offered, and only when tool_choice is "auto".
    2. It knows no customer and cannot calculate. Without a tool result it says so, or it guesses (and says that it guesses).
    3. When the messages end with a tool result, it words its answer from that result and from nothing else.
The last two questions play a model that misbehaves: it asks for a tool that does not exist, and it sends
arguments that are not JSON. Real models do both from time to time.

Run it after step 3, after step 4 and after step 5, and watch what changes.
"""
import json
import os
import re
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

if not hasattr(chat_api, "TOOLS"):
    sys.exit("There is no TOOLS in your mywork\\chat_api.py yet. Run this demo after step 2 or later.")

log = []


def rupees(number):
    """2940000 becomes 29,40,000: the Indian way of grouping digits."""
    digits = str(number)
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return ",".join(groups + [tail])


def request(name, arguments):
    call = SimpleNamespace(id="call_1", type="function", function=SimpleNamespace(name=name, arguments=arguments))
    return SimpleNamespace(content=None, tool_calls=[call])


def text(content):
    return SimpleNamespace(content=content, tool_calls=None)


def decide(messages, offered, tool_choice):
    last = messages[-1]
    if last["role"] == "tool":                                   # rule 3: word the answer from the tool result
        result = json.loads(last["content"])
        if "error" in result:
            return text("I am sorry, I could not get that for you.")
        if "outstanding" in result:
            return text(f"{result['customer']}, you still owe {rupees(result['outstanding'])} rupees on your {result['product']}. Your EMI of {rupees(result['emi'])} rupees is due on day {result['emi_day']} of every month.")
        return text(f"The EMI would be {rupees(result['emi'])} rupees a month.")
    question = last["content"]
    customer = re.search(r"C\d{4}", question)
    may_ask = tool_choice == "auto"
    if "close my account" in question and may_ask:               # a model that misbehaves: an invented tool
        return request("close_account", json.dumps({"customer_id": customer.group()}))
    if "broken" in question and may_ask:                         # a model that misbehaves: arguments that are not JSON
        return request("get_loan", '{"customer_id": C1003')
    if "owe" in question and customer:
        if "get_loan" in offered and may_ask:                    # rule 1
            return request("get_loan", json.dumps({"customer_id": customer.group()}))
        return text("I do not have access to your loan account.")   # rule 2
    if "EMI on" in question:
        if "emi" in offered and may_ask:
            return request("emi", json.dumps({"amount": 1000000, "annual_rate": 9, "years": 5}))
        return text("I cannot calculate that exactly. My guess is about 22,000 rupees a month.")
    return text("A fixed deposit is money you keep with the bank for a fixed time at a fixed rate.")


async def create(**kwargs):
    messages = [dict(m) for m in kwargs["messages"]]
    offered = [tool["function"]["name"] for tool in kwargs.get("tools", [])]
    choice = kwargs.get("tool_choice", "auto") if offered else "none"
    answer = decide(messages, offered, choice)
    log.append((messages, offered, kwargs.get("tool_choice", "not set"), answer))
    words = len(" ".join(str(m.get("content") or m.get("tool_calls")) for m in messages).split())
    return SimpleNamespace(choices=[SimpleNamespace(message=answer)], usage=SimpleNamespace(prompt_tokens=words))


chat_api.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
chat_api.MEMORY = "full"
http = TestClient(chat_api.app, raise_server_exceptions=False)

QUESTIONS = [
    "What is a fixed deposit?",
    "I am customer C1001. How much do I still owe on my home loan?",
    "What is the EMI on 10 lakh at 9 percent for 5 years?",
    "I am customer C1002. Please close my account.",
    "I am customer C1003. How much do I still owe? (the model sends broken arguments)",
]

results = []
for number, question in enumerate(QUESTIONS, start=1):
    log.clear()
    print(f"\nQUESTION {number}: {question}")
    response = http.post("/chat", json={"session_id": f"demo-{number}", "message": question})
    for count, (messages, offered, choice, answer) in enumerate(log, start=1):
        roles = ", ".join(m["role"] for m in messages)
        print(f"  call {count}  we send: {roles}   | tools offered: {', '.join(offered) or 'none'}   | tool_choice: {choice}")
        if messages[-1]["role"] == "tool":
            print(f"          the tool message says: {messages[-1]['content']}")
        if answer.tool_calls:
            call = answer.tool_calls[0]
            print(f"          the model ASKS: {call.function.name}  {call.function.arguments}")
        else:
            print(f"          the model answers: {answer.content}")
    if response.status_code != 200:
        print(f"  POST /chat answered {response.status_code}: the server crashed on this request")
        results.append((number, len(log), "-", f"{response.status_code} ERROR"))
        continue
    body = response.json()
    if body.get("reply") is None:
        print(f"  POST /chat returned: {body}")
        results.append((number, len(log), body.get("wants", "-"), "no answer yet (step 2)"))
        continue
    results.append((number, len(log), body.get("tool_used") or "-", body["reply"][:58]))

print("\nquestion   calls   tool asked for   what the customer got")
for number, calls, tool, got in results:
    print(f"{number:>8}   {calls:>5}   {tool:<14}   {got}")
