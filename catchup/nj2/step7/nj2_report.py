# New-joiner catch-up 2 · a second file that uses the first one
# Run from the adv-genai folder:  uv run python mywork\nj2_report.py
import os

from nj2_counter import Applicant, decide

min_score = int(os.getenv("MIN_CREDIT_SCORE", "650"))

kavya = Applicant("Kavya", 90000, 0, 780, 30000)
print(f"{kavya.name}: {decide(kavya, min_score=min_score)} (minimum score {min_score})")
