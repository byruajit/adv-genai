# Catch-up file: Session 19, end of step 3.
# Behind? From the adv-genai folder:  Copy-Item -Recurse -Force catchup\s19\step3\* mywork\
"""Session 19: play one conversation against POST /chat and show what every turn sends. Start the server first."""

import sys
import time
from pathlib import Path

import httpx

URL = "http://127.0.0.1:8009/chat"
SESSION_ID = sys.argv[1] if len(sys.argv) > 1 else "talk-1"
PAUSE = 2  # seconds to wait between two messages, so that we stay inside the provider's rate limit


if __name__ == "__main__":
    lines = Path("conversation.txt").read_text(encoding="utf-8").splitlines()
    total = 0
    for number, line in enumerate(lines, start=1):
        answer = httpx.post(URL, json={"session_id": SESSION_ID, "message": line}, timeout=60).json()
        if "reply" not in answer:
            print(number, "ERROR", answer)
            continue
        total += answer["prompt_tokens"]
        print(number, "sent", answer["messages_sent"], "tokens", answer["prompt_tokens"], "|", answer["reply"][:60])
        time.sleep(PAUSE)
    print("input tokens in total:", total)
