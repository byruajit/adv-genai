# New-joiner catch-up 2 · the loan counter · end of step 3: dicts, a list and a loop
# Run from the adv-genai folder:  uv run python mywork\nj2_counter.py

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
    total_emi = customer["existing_emi"] + customer["requested_emi"]
    ratio = total_emi / customer["monthly_income"]

    if customer["credit_score"] < 650:
        decision = "rejected: credit score below 650"
    elif ratio > 0.5:
        decision = "rejected: FOIR above 0.5"
    else:
        decision = "approved"

    print(f"{name}: FOIR {ratio:.2f}, {decision}")

    if decision == "approved":
        counts["approved"] += 1
    else:
        counts["rejected"] += 1

print(counts)
