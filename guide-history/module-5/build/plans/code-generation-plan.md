# Code Generation Plan: Module 5

## Step 1: Import the required modules
- [x] Add `import hmac`, `import hashlib`, and `import re` at the top of `links.py`
- [x] Keep the existing `import sqlite3` (already there)

---

## Step 2: Implement `sign()`
- [x] Replace the `NotImplementedError` with the HMAC-SHA256 implementation
- [x] Encode the payload as UTF-8: `payload.encode("utf-8")`
- [x] Create the HMAC: `hmac.new(key, payload.encode("utf-8"), hashlib.sha256)`
- [x] Return the hex digest: `.hexdigest()`
- [x] Confirm the signature is 64 lowercase hex characters

---

## Step 3: Implement `make_token()`
- [x] Replace the `NotImplementedError`
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

---

## Step 4: Implement `check_token()` — form validation
- [x] Replace the `NotImplementedError`
- [x] Strip the token and check if empty: return `("invalid", "", "")` immediately if so
- [x] Split on `"."` and check for exactly 4 parts
- [x] Unpack the parts: `claim_id, decision, expires_at_str, signature = parts`
- [x] Validate claim ID with regex: `re.fullmatch(r"EXP-\d+", claim_id)`
- [x] Validate decision: must be `"approve"` or `"reject"`
- [x] Validate expiry: `re.fullmatch(r"\d{1,12}", expires_at_str)`
- [x] Validate signature: `re.fullmatch(r"[0-9a-f]{64}", signature)`
- [x] Return `("invalid", "", "")` if any validation fails

---

## Step 5: Implement `check_token()` — signature validation
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare with `hmac.compare_digest(expected_sig, signature)` (not `==`)
- [x] Return `("invalid", "", "")` if signatures don't match

---

## Step 6: Implement `check_token()` — expiry validation
- [x] Parse the expiry string to int: `expires_at = int(expires_at_str)`
- [x] Check if expired: `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

---

## Step 7: Implement `record_decision()`
- [x] Replace the `NotImplementedError`
- [x] Execute the guarded UPDATE: `conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'", (new_status, "manager", claim_id))`
- [x] Store the cursor result
- [x] Return `cursor.rowcount == 1` (True if one row was updated, False otherwise)
- [x] Do not call `conn.commit()`

---

## Step 8: Run the unit tests
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] If any test fails, fix the implementation and run again

---

## Step 9: Run all tests
- [x] Run `uv run pytest` and confirm all tests pass (including earlier modules)

---

## Step 10: Run the integration tests
- [x] Run `uv run approvals.py list` to see waiting claims with links (file RC-10 as E013 if needed)
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve link>"` and confirm it prints "Decision recorded: approved"
- [x] Run the same command again and confirm it prints "Decision already recorded"

---

## Step 11: Run the linter
- [x] Run `uv run check.py` and confirm every line passes

---

## Notes

Each step builds on the previous one:
- Steps 1-3 create and sign tokens
- Steps 4-6 validate tokens (form, signature, expiry)
- Step 7 enforces first click wins
- Steps 8-11 verify everything works

The order matters: I can't test `check_token()` until `sign()` and `make_token()` work, and I can't run integration tests until all four functions are complete.
