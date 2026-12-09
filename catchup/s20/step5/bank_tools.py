# Catch-up file: Session 20, end of step 5.
# Behind? From the adv-genai folder:  Copy-Item -Recurse -Force catchup\s20\step5\* mywork\
"""Session 20: the bank's own records and calculations. Plain Python: there is no LLM in this file."""

LOANS = {
    "C1001": {"customer": "Kavya Reddy", "product": "home loan", "outstanding": 2940000, "emi": 27800, "emi_day": 5},
    "C1002": {"customer": "Arjun Mehta", "product": "car loan", "outstanding": 410000, "emi": 12400, "emi_day": 10},
    "C1003": {"customer": "Fatima Sheikh", "product": "personal loan", "outstanding": 85000, "emi": 4300, "emi_day": 15},
}


def get_loan(customer_id):
    if customer_id not in LOANS:
        return {"error": f"no customer {customer_id}"}
    return LOANS[customer_id]


def emi(amount, annual_rate, years):
    monthly_rate = annual_rate / 12 / 100
    months = years * 12
    growth = (1 + monthly_rate) ** months
    return {"emi": round(amount * monthly_rate * growth / (growth - 1))}


if __name__ == "__main__":
    print(get_loan("C1001"))
    print(get_loan("C9999"))
    print(emi(1000000, 9, 5))
