# Catch-up file: Session 19, end of step 2.
# Behind? From the adv-genai folder:  Copy-Item -Recurse -Force catchup\s19\step2\* mywork\
"""Session 19: a chat endpoint. The model forgets; our server remembers."""

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from openai import APIError, AsyncOpenAI
from pydantic import BaseModel, Field

load_dotenv(override=True)
client = AsyncOpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")

SYSTEM = "You are the assistant of Setu Bank. Answer in one or two short sentences."

app = FastAPI(title="Setu Bank Chat API")
sessions = {}


class ChatIn(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


async def ask(messages):
    try:
        reply = await client.chat.completions.create(model=MODEL, messages=messages)
    except APIError:
        raise HTTPException(status_code=502, detail="the LLM call failed")
    return reply.choices[0].message.content, reply.usage.prompt_tokens


@app.post("/chat")
async def chat(chat_in: ChatIn):
    if chat_in.session_id not in sessions:
        sessions[chat_in.session_id] = []
    history = sessions[chat_in.session_id]
    question = {"role": "user", "content": chat_in.message}
    messages = [{"role": "system", "content": SYSTEM}] + history + [question]
    answer, tokens = await ask(messages)
    history.append(question)
    history.append({"role": "assistant", "content": answer})
    return {"reply": answer, "messages_sent": len(messages), "prompt_tokens": tokens}


@app.get("/chat/{session_id}")
def show(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail=f"no session {session_id}")
    return {"session_id": session_id, "messages": sessions[session_id]}
