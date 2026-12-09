# Catch-up file: Session 20, end of step 5.
# Behind? From the adv-genai folder:  Copy-Item -Recurse -Force catchup\s20\step5\* mywork\
"""Session 19: a chat endpoint. The model forgets; our server remembers.
Session 20: the model can ask for a tool; our server runs it."""

import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from openai import APIError, AsyncOpenAI
from pydantic import BaseModel, Field

from bank_tools import emi, get_loan

load_dotenv(override=True)
client = AsyncOpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")

SYSTEM = "You are the assistant of Setu Bank. Answer in one or two short sentences."
SUMMARY_PROMPT = "Summarise this conversation between a customer and Setu Bank in at most three sentences. Keep every name, product, amount and date."
MEMORY = "full"  # "full", "window" or "summary"
KEEP = 4  # the window: how many of the latest messages we send again
MAX_MESSAGES = 6  # with more messages than this in the history, the oldest are folded into the summary

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_loan",
            "description": "Look up one customer's loan in the bank's records: product, outstanding amount in rupees, EMI in rupees, EMI day of the month.",
            "parameters": {
                "type": "object",
                "properties": {"customer_id": {"type": "string", "description": "The customer id, for example C1001"}},
                "required": ["customer_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "emi",
            "description": "Calculate the monthly EMI in rupees for a loan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number", "description": "The loan amount in rupees, for example 1000000 for 10 lakh"},
                    "annual_rate": {"type": "number", "description": "The interest rate in percent per year, for example 9"},
                    "years": {"type": "number", "description": "The length of the loan in years"},
                },
                "required": ["amount", "annual_rate", "years"],
            },
        },
    },
]
AVAILABLE = {"get_loan": get_loan, "emi": emi}

app = FastAPI(title="Setu Bank Chat API")
sessions = {}
summaries = {}


class ChatIn(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


async def ask(messages):
    try:
        reply = await client.chat.completions.create(model=MODEL, messages=messages)
    except APIError:
        raise HTTPException(status_code=502, detail="the LLM call failed")
    return reply.choices[0].message.content, reply.usage.prompt_tokens


async def ask_with_tools(messages, tool_choice):
    try:
        reply = await client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, tool_choice=tool_choice)
    except APIError:
        raise HTTPException(status_code=502, detail="the LLM call failed")
    return reply.choices[0].message, reply.usage.prompt_tokens


def run_tool(name, arguments):
    if name not in AVAILABLE:
        return {"error": f"no tool {name}"}
    try:
        return AVAILABLE[name](**json.loads(arguments))
    except Exception as problem:
        return {"error": f"{name} failed: {problem}"}


def window(history, keep):
    return history[-keep:]


def build_messages(session_id, question):
    history = sessions[session_id]
    system = SYSTEM
    if MEMORY == "window":
        history = window(history, KEEP)
    if MEMORY == "summary" and session_id in summaries:
        system = SYSTEM + "\nEarlier in this conversation: " + summaries[session_id]
    return [{"role": "system", "content": system}] + history + [question]


async def fold(session_id):
    history = sessions[session_id]
    text = "Summary so far: " + summaries.get(session_id, "nothing yet") + "\n"
    for message in history[:-KEEP]:
        text += message["role"] + ": " + message["content"] + "\n"
    summary, tokens = await ask([{"role": "system", "content": SUMMARY_PROMPT}, {"role": "user", "content": text}])
    summaries[session_id] = summary
    del history[:-KEEP]
    return tokens


@app.post("/chat")
async def chat(chat_in: ChatIn):
    if chat_in.session_id not in sessions:
        sessions[chat_in.session_id] = []
    history = sessions[chat_in.session_id]
    question = {"role": "user", "content": chat_in.message}
    messages = build_messages(chat_in.session_id, question)
    message, tokens = await ask_with_tools(messages, "auto")
    tool_used = None
    if message.tool_calls:
        call = message.tool_calls[0]
        tool_used = call.function.name
        result = run_tool(call.function.name, call.function.arguments)
        request = {"id": call.id, "type": "function", "function": {"name": call.function.name, "arguments": call.function.arguments}}
        messages.append({"role": "assistant", "tool_calls": [request]})
        messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})
        message, more = await ask_with_tools(messages, "none")
        tokens += more
    answer = message.content
    history.append(question)
    history.append({"role": "assistant", "content": answer})
    if MEMORY == "summary" and len(history) > MAX_MESSAGES:
        tokens += await fold(chat_in.session_id)
    return {"reply": answer, "messages_sent": len(messages), "prompt_tokens": tokens, "tool_used": tool_used}


@app.get("/chat/{session_id}")
def show(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail=f"no session {session_id}")
    return {"session_id": session_id, "summary": summaries.get(session_id, ""), "messages": sessions[session_id]}
