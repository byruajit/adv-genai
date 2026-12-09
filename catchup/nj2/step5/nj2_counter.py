# New-joiner catch-up 2 · the loan counter · end of step 5: errors
# Run from the adv-genai folder:  uv run python mywork\nj2_counter.py


def foir(customer):
    """All EMIs divided by income."""
    total_emi = customer["existing_emi"] + customer["requested_emi"]
    return total_emi / customer["monthly_income"]


def check_form(customer):
    """Refuse a form that is filled in wrongly. Says nothing when the form is fine."""
    if customer["monthly_income"] <= 0:
        raise ValueError("monthly_income must be positive")
    if customer["credit_score"] < 300 or customer["credit_score"] > 900:
        raise ValueError("credit_score must be between 300 and 900")


def decide(customer, min_score=650, max_foir=0.5):
    """Check the form, then give back one decision, as text."""
    check_form(customer)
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
zoya = {
    "name": "Zoya",
    "monthly_income": 0,
    "existing_emi": 0,
    "credit_score": 700,
    "requested_emi": 10000,
}
queue = [ravi, meera, arjun, zoya]

counts = {"approved": 0, "rejected": 0, "invalid": 0}

for customer in queue:
    name = customer["name"]
    try:
        decision = decide(customer)
        print(f"{name}: FOIR {foir(customer):.2f}, {decision}")
        if decision == "approved":
            counts["approved"] += 1
        else:
            counts["rejected"] += 1
    except ValueError as e:
        print(f"{name}: cannot process, {e}")
        counts["invalid"] += 1

print(counts)
