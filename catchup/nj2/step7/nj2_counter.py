# New-joiner catch-up 2 · the loan counter · end of step 7: two files, an import and a setting
# Run from the adv-genai folder:  uv run python mywork\nj2_counter.py
from dataclasses import dataclass


@dataclass
class Applicant:
    """The application form: one named box per detail."""
    name: str
    monthly_income: float
    existing_emi: float
    credit_score: int
    requested_emi: float

    def foir(self):
        """All EMIs divided by income, for THIS applicant."""
        return (self.existing_emi + self.requested_emi) / self.monthly_income


def check_form(customer):
    """Refuse a form that is filled in wrongly. Says nothing when the form is fine."""
    if customer.monthly_income <= 0:
        raise ValueError("monthly_income must be positive")
    if customer.credit_score < 300 or customer.credit_score > 900:
        raise ValueError("credit_score must be between 300 and 900")


def decide(customer, min_score=650, max_foir=0.5):
    """Check the form, then give back one decision, as text."""
    check_form(customer)
    ratio = customer.foir()
    if customer.credit_score < min_score:
        return f"rejected: credit score below {min_score}"
    if ratio > max_foir:
        return f"rejected: FOIR above {max_foir}"
    return "approved"


ravi = Applicant("Ravi", 80000, 10000, 720, 15000)
meera = Applicant("Meera", 40000, 5000, 600, 10000)
arjun = Applicant("Arjun", 60000, 20000, 750, 25000)
zoya = Applicant(name="Zoya", monthly_income=0, existing_emi=0, credit_score=700, requested_emi=10000)
queue = [ravi, meera, arjun, zoya]

if __name__ == "__main__":
    counts = {"approved": 0, "rejected": 0, "invalid": 0}

    for customer in queue:
        name = customer.name
        try:
            decision = decide(customer)
            print(f"{name}: FOIR {customer.foir():.2f}, {decision}")
            if decision == "approved":
                counts["approved"] += 1
            else:
                counts["rejected"] += 1
        except ValueError as e:
            print(f"{name}: cannot process, {e}")
            counts["invalid"] += 1

    print(counts)
