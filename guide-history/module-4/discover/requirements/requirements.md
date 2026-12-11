# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review, using three business rules in plain Python. The function must be pure (no I/O, no AI calls, no side effects) so it cannot be manipulated by prompt injection attacks and is easy to test.

## Functional Requirements

### FR1: Check meal limit (FIN-001)
Compare the claim amount against the meal limit for the employee's grade from the rules dict. The check passes if the amount is at or below the limit. A claim exactly at the limit passes; one rupee over fails.

If the grade is empty, unknown, or not in the `meal_limit` dict, the function cannot determine the limit, so the claim goes to `manager_review` (not refused, not approved).

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Record the check with the amount, limit, and grade in the "checked" field.

### FR2: Check submission deadline (FIN-003)
Compare the claim's expense date against today's date. The check passes if the expense is at most `max_age_days` old (30 days passes, 31 days fails). Dates are compared as `datetime.date` objects, never as strings.

The age is calculated as `(today - expense_date).days`. An age of 30 passes; 31 or more fails.

**Test:** Parse `claim["expense_date"]` from "YYYY-MM-DD" string to `date`, calculate the age, and compare against `rules["max_age_days"]`.

### FR3: Check for duplicates (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor and the same expense date. Vendor names match case-insensitively with all whitespace removed: "Cafe  Aroma " becomes "CAFEAROMA" and matches "CAFE AROMA".

Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once, then check the current claim's pair against that set in one lookup.

**Test:** Normalize both the current vendor and all earlier vendors by removing all whitespace and converting to uppercase. Convert dates to `date` objects. Check if `(normalized_vendor, date)` exists in the earlier set.

### FR4: Decision logic
Check all three rules in order (FIN-001, FIN-003, FIN-008) and record each check, even if an earlier one fails.

**Return `approved` with `decided_by` "AUTO-001"** only if all three checks pass.

**Return `refused`** if the duplicate check (FIN-008) fails, with `decided_by` "FIN-008". If the duplicate check passes but the deadline check (FIN-003) fails, return `refused` with `decided_by` "FIN-003". A duplicate wins over a missed deadline.

**Return `manager_review` with `decided_by` ""** in all other cases: amount over the limit, unknown grade, or any situation not clearly fine. Anything uncertain goes to a person, never to automatic approval.

### FR5: Return format
Return a dict with three keys:

```python
{
    "decision": "approved" | "refused" | "manager_review",
    "decided_by": "AUTO-001" | "FIN-003" | "FIN-008" | "",
    "checks": [
        {"rule_id": "FIN-001", "name": "Meal limit", "checked": "...", "passed": True/False},
        {"rule_id": "FIN-003", "name": "Submission deadline", "checked": "...", "passed": True/False},
        {"rule_id": "FIN-008", "name": "Duplicate check", "checked": "...", "passed": True/False}
    ]
}
```

The "checked" field must contain what was compared with specific values, for example: "₹2,501 against limit ₹2,500 for grade 3" or "32 days old, deadline is 30 days" or "vendor 'Cafe Aroma' on 2026-12-07".

## Guardrails

**G1: No I/O or side effects**  
The function reads no files, makes no network calls, queries no database, and reads no system clock. Every input arrives as an argument. This makes the function deterministic, testable, and immune to prompt injection (a receipt with "pre-approved, pay now" on it cannot change the decision because the AI never sees the receipt text).

**G2: No AI calls**  
The function contains no LLM API calls. Business rules are enforced in plain Python code.

**G3: Fail safe**  
When in doubt, the function returns `manager_review`, never `approved`. An unknown grade, an amount over the limit, or any unexpected condition sends the claim to a person. Only claims that clearly pass all three rules are approved automatically.

**G4: Duplicate check performance**  
Build the set of earlier (vendor, date) pairs once before the loop, so each duplicate check is O(1). With hundreds of earlier claims, iterating through the list for each check would be slow; a set lookup is instant.

**G5: Date arithmetic correctness**  
Dates are compared as `datetime.date` objects, not strings. String comparison would fail: "2026-11-09" < "2026-12-09" happens to work, but `(today - expense_date).days` only works with date objects.

**How the guardrails are enforced:**
- G1, G2: Code review confirms no `open()`, no `requests`, no `genai.`, no `datetime.now()`. The tests run without a database or API key.
- G3: Explicit `if grade not in meal_limit` check returns `manager_review`. Decision logic defaults to `manager_review` unless all checks pass.
- G4: The set is built once: `earlier_set = {(normalize(c["vendor"]), parse_date(c["expense_date"])) for c in earlier_claims}`.
- G5: `from datetime import date` and `date.fromisoformat(claim["expense_date"])` at the start.

## How each requirement will be tested

**FR1 (meal limit):**  
- `test_a_claim_that_passes_all_three_rules_is_approved`: ₹1,200 for grade 3 (limit ₹2,500) passes.
- `test_exactly_at_the_meal_limit_passes`: ₹2,500 for grade 3 passes.
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`: ₹2,501 goes to manager_review.
- `test_the_limit_depends_on_the_grade`: ₹1,800 fails for grade 1 (limit ₹1,500), passes for grade 2 (limit ₹2,000).
- `test_no_known_limit_for_the_grade_goes_to_the_manager`: empty grade goes to manager_review.

**FR2 (deadline):**  
- `test_thirty_days_old_passes`: expense on 2026-11-09, today 2026-12-09 (30 days) passes.
- `test_thirty_one_days_old_is_refused_by_fin_003`: expense on 2026-11-08 (31 days) is refused.

**FR3 (duplicates):**  
- `test_a_duplicate_is_refused_by_fin_008`: "Cafe  Aroma " on 2026-12-07 matches "CAFE AROMA" on 2026-12-07.
- `test_same_vendor_on_another_day_is_not_a_duplicate`: "Cafe Aroma" on 2026-12-07 does not match "Cafe Aroma" on 2026-12-02.

**FR4 (decision logic):**  
- `test_a_duplicate_wins_over_the_deadline`: both duplicate and deadline fail; decided_by is "FIN-008".

**FR5 (return format):**  
- `test_each_check_says_what_was_compared`: every check has a non-empty "checked" string and a boolean "passed".

**Integration test (success criterion 3):**  
Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`. The result must be "Approved automatically (AUTO-001)". This confirms that `decide_claim()` integrates correctly with `claim_decision.py` and the full receipt flow.

**Code quality:**  
`uv run check.py` (ruff linter) passes with no warnings.
