r"""Session 20 practice: after class, on your own. Three levels: easy, medium, hard.

First copy this file into your own folder (from adv-genai):
    copy starters\s20_practice.py mywork\s20_practice.py
Work in mywork\s20_practice.py. Then check it from the adv-genai folder:
    uv run pytest tests/test_s20_practice.py -k easy
    uv run pytest tests/test_s20_practice.py -k medium
    uv run pytest tests/test_s20_practice.py -k hard
    uv run pytest tests/test_s20_practice.py            all: 6 passed

No LLM, no server and no key are needed: these are three small functions that work on tool descriptions,
the dicts you wrote in TOOLS in class. One tool description looks like this:
    {"type": "function",
     "function": {"name": "get_loan",
                  "description": "Look up one customer's loan ...",
                  "parameters": {"type": "object",
                                 "properties": {"customer_id": {"type": "string", "description": "..."}},
                                 "required": ["customer_id"]}}}
Look back at TOOLS, AVAILABLE and run_tool in mywork\chat_api.py.
"""
import json


# ---- EASY ------------------------------------------------------------------
# The demo printed "tools offered: get_loan, emi". Write the function behind it.
# Return the list of the names of all tools in a TOOLS list, in the same order.
# An empty list of tools gives an empty list.
#   tool_names(TOOLS)   gives ["get_loan", "emi"]
def tool_names(tools):
    pass


# ---- MEDIUM ----------------------------------------------------------------
# Typing a tool description by hand is long, and one wrong bracket breaks it. Write a function that builds one.
#   name          the name of the function, a string
#   description   what the tool does, a string
#   parameters    a dict: the parameter's name -> its JSON type ("string" or "number")
# Every parameter is required, in the order of the dict.
# A property here has only a type: {"customer_id": {"type": "string"}}
#   describe("get_loan", "Look up a loan.", {"customer_id": "string"})   gives
#   {"type": "function",
#    "function": {"name": "get_loan", "description": "Look up a loan.",
#                 "parameters": {"type": "object",
#                                "properties": {"customer_id": {"type": "string"}},
#                                "required": ["customer_id"]}}}
def describe(name, description, parameters):
    pass


# ---- HARD ------------------------------------------------------------------
# In class run_tool let Python find out that the arguments were wrong. A careful service checks them BEFORE it runs anything.
# `tool` is one tool description (as above). `arguments` is the JSON TEXT that the model sent.
# Return a list of problems, as strings. An empty list means: the arguments are fine.
#   - the text is not JSON                         ->  ["arguments are not JSON"]   (and nothing else)
#   - a required parameter is missing              ->  "missing: amount"
#   - a parameter that the tool does not describe  ->  "not expected: branch"
#   - the type is wrong                            ->  "amount should be a number"   or   "customer_id should be a string"
#       "string" means a Python str. "number" means an int or a float, but NOT a bool (in Python, True is an int).
# Order of the list: first the missing ones (in the order of "required"), then the others in the order of the arguments.
#   hint: json.loads raises ValueError for text that is not JSON; isinstance(value, str) checks a type.
def check_arguments(tool, arguments):
    pass
