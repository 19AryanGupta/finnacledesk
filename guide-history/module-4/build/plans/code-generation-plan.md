# Code Generation Plan: Module 4

## File: `claim_rules.py`

### Step 1: Import datetime.date
- [x] Add `from datetime import date` import if not already present (it is)
- [x] Verify the import is at the top of the file

### Step 2: Create vendor normalization helper
- [x] Write a helper function `_normalize_vendor(vendor: str) -> str` inside `decide_claim()`
- [x] Strip all whitespace: `vendor.replace(" ", "").replace("\t", "").replace("\n", "")`
- [x] Convert to uppercase: `.upper()`
- [x] Return the normalized string
- [x] Why: This ensures "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all match

### Step 3: Parse dates and build duplicate detection set
- [x] Parse the claim's expense_date: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Build the earlier claims set in one comprehension: `earlier_set = {(_normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"])) for c in earlier_claims}`
- [x] Why: Set lookup is O(1), and we build it once before checking

### Step 4: Implement FIN-001 (meal limit check)
- [x] Get the grade: `grade = claim["grade"]`
- [x] Get the meal limits dict: `meal_limits = rules["meal_limit"]`
- [x] Check if grade exists in meal_limits and is non-empty
- [x] If grade is in limits: `limit = meal_limits[grade]`, compare `claim["amount"] <= limit`
- [x] If grade not in limits: `limit = None`, check fails (passes=False)
- [x] Build the check dict with rule_id="FIN-001", name="Meal limit", checked string showing amount/limit/grade, and passed boolean
- [x] Why: We need to handle the case where grade is "" or not in the dict

### Step 5: Implement FIN-003 (deadline check)
- [x] Get max_age_days: `max_age = rules["max_age_days"]`
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Check passes if `age_days <= max_age`
- [x] Build the check dict with rule_id="FIN-003", name="Submission deadline", checked string showing age and limit, and passed boolean
- [x] Why: Date arithmetic requires date objects, not strings

### Step 6: Implement FIN-008 (duplicate check)
- [x] Normalize the current vendor: `current_vendor_norm = _normalize_vendor(claim["vendor"])`
- [x] Create the current pair: `current_pair = (current_vendor_norm, expense_date)`
- [x] Check if pair exists: `is_duplicate = current_pair in earlier_set`
- [x] Check passes if NOT a duplicate: `passed = not is_duplicate`
- [x] Build the check dict with rule_id="FIN-008", name="Duplicate check", checked string showing vendor and date, and passed boolean
- [x] Why: Set membership test is the fastest way to check duplicates

### Step 7: Build the checks list
- [x] Create the list: `checks = [fin001_check, fin003_check, fin008_check]`
- [x] Verify all three checks are in the correct order
- [x] Why: The return format requires this specific order

### Step 8: Determine decision and decided_by
- [x] If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if all three checks passed: `decision = "approved"`, `decided_by = "AUTO-001"`
- [x] Else (FIN-001 failed or grade unknown): `decision = "manager_review"`, `decided_by = ""`
- [x] Why: Duplicate wins over deadline, and anything not clearly approved goes to manager_review

### Step 9: Return the result dict
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] Verify the return matches the docstring's format
- [x] Remove the `raise NotImplementedError` line

### Step 10: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py`
- [x] Run `uv run pytest` (all tests)
- [x] Run `uv run check.py`
- [x] Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`
- [x] If any test fails, analyze the failure, fix the code, and re-run

## Implementation notes

**Why a helper function for normalization:** Keeps the main logic readable and ensures consistency.

**Why build the set first:** Avoids O(n) iteration for each duplicate check. With 100 earlier claims, checking each one would be 100 comparisons; a set lookup is 1.

**Why parse dates immediately:** The docstring requires date comparison, and age calculation needs date objects.

**Why check order matters:** The docstring specifies FIN-001, FIN-003, FIN-008, and the tests verify this order.

**Why duplicate wins over deadline:** The test `test_a_duplicate_wins_over_the_deadline` and the docstring explicitly state this priority.
