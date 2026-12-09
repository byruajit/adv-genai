# New-joiner catch-up 2 · the loan counter · end of step 4: functions
# Run from the adv-genai folder:  uv run python mywork\nj2_counter.py


def foir(customer):
    """All EMIs divided by income."""
    total_emi = customer["existing_emi"] + customer["requested_emi"]
    return total_emi / customer["monthly_income"]


def decide(customer, min_score=650, max_foir=0.5):
    """Give back one decision, as text."""
    ratio = foir(customer)
    if customer["credit_score"] < min_score:
        return f"rejected: credit score below {min_score}"
    if ratio > max_foir:
        return f"rejected: FOIR above {max_foir}"
    return "approved"


ravi = {
    "name": "Ravi",
    "monthly_income": 80000,
    "existing_emi": 10000,
    "credit_score": 720,
    "requested_emi": 15000,
}
meera = {
    "name": "Meera",
    "monthly_income": 40000,
    "existing_emi": 5000,
    "credit_score": 600,
    "requested_emi": 10000,
}
arjun = {
    "name": "Arjun",
    "monthly_income": 60000,
    "existing_emi": 20000,
    "credit_score": 750,
    "requested_emi": 25000,
}
queue = [ravi, meera, arjun]

counts = {"approved": 0, "rejected": 0}

for customer in queue:
    name = customer["name"]
    decision = decide(customer)
    print(f"{name}: FOIR {foir(customer):.2f}, {decision}")

    if decision == "approved":
        counts["approved"] += 1
    else:
        counts["rejected"] += 1

print(counts)
