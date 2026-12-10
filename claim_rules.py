"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    def _normalize_vendor(vendor: str) -> str:
        """Remove all whitespace and convert to uppercase for case-insensitive comparison."""
        return "".join(vendor.split()).upper()

    # Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build duplicate detection set once: O(n) construction, then O(1) lookup
    earlier_set = {
        (_normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"]))
        for c in earlier_claims
    }
    
    # FIN-001: Meal limit check
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = claim["amount"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        limit = None
        fin001_passed = False
        fin001_checked = f"grade '{grade}' not in meal limits {list(meal_limits.keys())}"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # FIN-003: Submission deadline check
    max_age = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old, deadline is {max_age} days"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # FIN-008: Duplicate check
    current_vendor_norm = _normalize_vendor(claim["vendor"])
    current_pair = (current_vendor_norm, expense_date)
    is_duplicate = current_pair in earlier_set
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{claim['vendor']}' on {expense_date}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Build checks list in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Determine decision and decided_by
    if not fin008_passed:
        # Duplicate wins over deadline
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Past deadline
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # Over limit or unknown grade: not clearly fine, goes to manager
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
