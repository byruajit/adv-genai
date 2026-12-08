"""Session 17: measure a prompt version on the golden set. Start the server first."""

import time

import httpx
import pandas as pd

API = "http://127.0.0.1:8008"
CASES_FILE = "golden.csv"
PAUSE = 4  # seconds to wait between two complaints, so that we stay inside the provider's rate limit


def score(cases, answers):
    result = {"cases": len(cases), "category": 0, "urgency": 0, "both": 0, "errors": 0}
    for case, answer in zip(cases, answers):
        if "category" not in answer:
            result["errors"] += 1
            continue
        category_ok = answer["category"] == case["category"]
        urgency_ok = answer.get("urgency") == case["urgency"]
        if category_ok:
            result["category"] += 1
        if urgency_ok:
            result["urgency"] += 1
        if category_ok and urgency_ok:
            result["both"] += 1
    return result


def percent(part, whole):
    return round(100 * part / whole, 1)


if __name__ == "__main__":
    cases = pd.read_csv(CASES_FILE).to_dict("records")
    answers = []
    for case in cases:
        answer = httpx.post(f"{API}/classify", json={"text": case["text"]}, timeout=60).json()
        answers.append(answer)
        if score([case], [answer])["both"] == 0:
            print("MISS", case["id"], case["category"], case["urgency"], "->", answer.get("category"), answer.get("urgency"), "|", case["text"][:50])
        time.sleep(PAUSE)
    result = score(cases, answers)
    n = result["cases"]
    print(f"category {result['category']} of {n} ({percent(result['category'], n)}%)")
    print(f"urgency  {result['urgency']} of {n} ({percent(result['urgency'], n)}%)")
    print(f"both     {result['both']} of {n} ({percent(result['both'], n)}%)")
    print(f"errors   {result['errors']}")
