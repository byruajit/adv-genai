# New-joiner catch-up 2 · the loan counter · end of step 2: decisions
# Run from the adv-genai folder:  uv run python mywork\nj2_counter.py

name = "Ravi"
monthly_income = 80000
existing_emi = 10000
credit_score = 720
requested_emi = 15000

total_emi = existing_emi + requested_emi
ratio = total_emi / monthly_income

if credit_score < 650:
    decision = "rejected: credit score below 650"
elif ratio > 0.5:
    decision = "rejected: FOIR above 0.5"
else:
    decision = "approved"

print(name, "pays", total_emi, "out of", monthly_income)
print(f"{name}: FOIR {ratio:.2f}, {decision}")
