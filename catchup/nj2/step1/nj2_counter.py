# New-joiner catch-up 2 · the loan counter · end of step 1: values and names
# Run from the adv-genai folder:  uv run python mywork\nj2_counter.py

name = "Ravi"
monthly_income = 80000
existing_emi = 10000
credit_score = 720
requested_emi = 15000

total_emi = existing_emi + requested_emi
ratio = total_emi / monthly_income

print(name, "pays", total_emi, "out of", monthly_income)
print(f"{name}: FOIR {ratio:.2f}")
