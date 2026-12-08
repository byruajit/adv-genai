r"""Session 19 practice: after class, on your own. Three levels: easy, medium, hard.

First copy this file into your own folder (from adv-genai):
    copy starters\s19_practice.py mywork\s19_practice.py
Work in mywork\s19_practice.py. Then check it from the adv-genai folder:
    uv run pytest tests/test_s19_practice.py -k easy
    uv run pytest tests/test_s19_practice.py -k medium
    uv run pytest tests/test_s19_practice.py -k hard
    uv run pytest tests/test_s19_practice.py            all: 6 passed

No LLM, no server and no key are needed: these are three small functions that work on a history,
the list of messages you built in class. Every message is a dict with "role" and "content":
    {"role": "user", "content": "What is a fixed deposit?"}
Look back at window, fold and build_messages in mywork\chat_api.py.
"""


# ---- EASY ------------------------------------------------------------------
# In class the window counted MESSAGES. A product owner thinks in EXCHANGES: one question and its answer.
# Return the last `exchanges` exchanges of the history, that is the last 2 * exchanges messages.
# Careful with 0: history[-0:] is the WHOLE list, because -0 is 0. For 0 exchanges return an empty list.
#   last_exchanges(history_of_6_messages, 2)   gives the last 4 messages
#   last_exchanges(history_of_6_messages, 0)   gives []
def last_exchanges(history, exchanges):
    pass


# ---- MEDIUM ----------------------------------------------------------------
# fold() in class turned old messages into text for the summary call, with the labels "user" and "assistant".
# Write the text a person would like to read. One line per message:
#   a message with role "user"       becomes   Customer: <content>
#   a message with role "assistant"  becomes   Bank: <content>
# Join the lines with "\n". An empty history gives an empty string "".
#   hint: build a list of lines, then "\n".join(lines)
def transcript(history):
    pass


# ---- HARD ------------------------------------------------------------------
# A window by SIZE, not by count. Long messages cost more than short ones, so real systems cut by budget.
# Keep the LATEST exchanges whose words fit inside max_words, and drop the older ones.
#   - Count the words of a message with len(message["content"].split()).
#   - Work in whole exchanges (two messages at a time), from the newest back to the oldest.
#   - Stop at the first exchange that does not fit. Do not skip it and take an older, shorter one.
#   - The newest exchange is ALWAYS kept, even when it is over the budget on its own.
# Return a new list, in the original order. Do not change the history you were given.
def fit_budget(history, max_words):
    pass
