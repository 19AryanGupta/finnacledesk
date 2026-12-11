# Execution Plan: Module 4

## Files to change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

**Changes:**
- Parse the expense date string to a `date` object
- Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` for O(1) duplicate lookup
- Check FIN-001: compare amount against `rules["meal_limit"][grade]`, handle missing/unknown grade
- Check FIN-003: calculate `(today - expense_date).days` and compare against `rules["max_age_days"]`
- Check FIN-008: normalize current vendor, check if `(normalized_vendor, date)` exists in the earlier set
- Build the checks list with detailed "checked" strings
- Determine decision and decided_by based on which checks passed
- Return the dict with decision, decided_by, and checks

**Why only this file:** The task specifies "Change only `claim_rules.py`". All other files are given and working.

## Tests to write

No new test files required. The locked test file `tests/test_module4.py` has 11 tests covering all requirements:
- Meal limit: at limit, over limit, by grade, unknown grade
- Deadline: 30 days passes, 31 days fails
- Duplicates: same vendor+date, different date, case/whitespace insensitive
- Decision priority: duplicate wins over deadline
- Return format: checks with "checked" field

If I want to add edge-case tests during development, I'll create `tests/test_module4_extra.py` (not required for completion).

## Tests to run

1. `uv run pytest tests/test_module4.py` — the locked tests for this module
2. `uv run pytest` — all tests including earlier modules (regression check)
3. `uv run check.py` — ruff linter for code quality
4. Integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — should give "Approved automatically (AUTO-001)"

## What I will not do

- **Not changing given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other application files
- **Not changing the locked test:** `tests/test_module4.py` stays as-is
- **Not adding features:** No logging, no metrics, no config file, no database optimization, no extra validation beyond the three rules. The function does exactly what the docstring describes.
- **Not using AI:** No LLM calls, no "smart" vendor matching beyond the specified normalization (remove whitespace, uppercase)
- **Not adding I/O:** No file reads, no database queries, no network calls, no system clock access inside `decide_claim()`

## Work breakdown

This is one unit of work:
1. Implement the helper function to normalize vendor names
2. Implement the three rule checks in order
3. Implement the decision logic
4. Run all four tests from "Tests to run" above
5. Fix any failures and re-run until all pass

Estimated: one implementation turn, one or two fix turns if needed.
