# Execution Plan: Module 5

## Files to change

**`links.py`** — the only file I will change. I'll implement the four functions:
1. `sign()` — HMAC-SHA256 signature as 64 hex characters
2. `make_token()` — build the four-part token with signature
3. `check_token()` — validate form, signature and expiry
4. `record_decision()` — guarded UPDATE for first click wins

No other files change. The given files (`approvals.py`, `approval_pages.py`) already work and call these functions. The locked test file (`tests/test_module5.py`) defines what the functions must do.

---

## Tests to run

**Unit tests:** `uv run pytest tests/test_module5.py`  
The locked tests cover every requirement: HMAC-SHA256 signature, token form validation, signature comparison with `hmac.compare_digest`, expiry boundary (`now >= expires_at`), and first click wins with the guarded UPDATE.

**All tests:** `uv run pytest`  
Confirms that filling in these functions does not break earlier modules' tests.

**Integration tests:**
1. `uv run approvals.py list` — shows waiting claims with Approve and Reject links (file RC-10 as E013 if none waiting)
2. `uv run approvals.py decide "<approve link>"` — first call prints "Decision recorded: approved"
3. Run the same command again — prints "Decision already recorded"

**Code quality:** `uv run check.py`  
Ruff linter passes every line with no warnings.

---

## What I will not do

- I will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py`. They are given and already work.
- I will not add web routes or database schema changes. The infrastructure is complete.
- I will not implement link expiry renewal or revocation. Links expire after 48 hours; there is no "extend" or "cancel" feature.
- I will not add logging inside the four functions. `approvals.py` already logs the outcomes.
- I will not create the secret key or manage `data/approval.key`. `approvals.py` creates it on first use.

---

## Summary

This is one unit of work: implement four functions in `links.py` to create signed tokens, validate them, and enforce first click wins. The locked tests define the exact behavior. The integration tests confirm the manager can approve or reject claims from the terminal and that duplicate decisions are ignored.
