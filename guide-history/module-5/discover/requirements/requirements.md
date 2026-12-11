# Requirements: Module 5 — Signed Approval Links

## Goal

Implement four functions in `links.py` to create and validate signed Approve and Reject links for the manager, and to enforce "first click wins" when recording decisions. A link carries an HMAC-SHA256 signature so it cannot be forged or altered. The first click to Approve or Reject a claim wins; a second click changes nothing, even if both arrive at the same moment.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256

`sign(payload: str, key: bytes) -> str` computes the HMAC-SHA256 of the payload (encoded as UTF-8) using the given key, and returns it as 64 lowercase hexadecimal characters.

The signature is the output of `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`.

**Test:** The locked test `test_the_signature_is_hmac_sha256_in_hex` checks that `sign("EXP-0035.approve.1800172800", b"k" * 32)` returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`, that different payloads and different keys produce different signatures, and that every character in the output is a hex digit (0-9, a-f).

---

### FR2: Make a signed token

`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

For example, if `claim_id` is `"EXP-0035"`, `decision` is `"approve"`, and `expires_at` is `1800172800`, the payload to sign is `"EXP-0035.approve.1800172800"`, and the token is `"EXP-0035.approve.1800172800.<signature>"`.

**Test:** The locked test `test_a_good_link_works` checks that the token starts with the claim ID and decision, has exactly three dots (four parts), and that `check_token()` accepts it as valid.

---

### FR3: Check a token's form, signature and expiry

`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` validates a token and returns `(outcome, claim_id, decision)`.

**Outcome values:**
- `"invalid"`: the token does not match the expected form, or the signature does not match. Return `("invalid", "", "")`.
- `"expired"`: the form and signature are correct, but `now >= expires_at` (the token has reached or passed its expiry time). Return `("expired", claim_id, decision)`.
- `"ok"`: the form, signature and expiry are all correct. Return `("ok", claim_id, decision)`.

**Form validation** (check before computing the signature):
1. If the token is empty or contains only whitespace, return `("invalid", "", "")` immediately.
2. Split the stripped token on `"."`. It must have exactly four parts: `claim_id`, `decision`, `expires_at`, `signature`.
3. The claim ID must match the pattern `EXP-\d+` (letters "EXP", a hyphen, then one or more digits).
4. The decision must be exactly `"approve"` or `"reject"`.
5. The expiry must be a string of 1 to 12 digits (a Unix timestamp).
6. The signature must be exactly 64 hexadecimal characters (0-9, a-f).

If any of these checks fail, return `("invalid", "", "")`.

**Signature validation:**
Compute the signature of `claim_id.decision.expires_at` using `sign()`, then compare it to the signature from the token using `hmac.compare_digest(computed, provided)`, never `==`. This constant-time comparison prevents timing attacks: even if most of a forged signature is correct, the time taken to reject it does not reveal how close the attacker was.

If the signatures do not match, return `("invalid", "", "")`.

**Expiry validation:**
Parse the expiry string to an integer. If `now >= expires_at`, return `("expired", claim_id, decision)`. Otherwise return `("ok", claim_id, decision)`.

**Test:** The locked tests cover:
- `test_a_good_link_works`: a valid token with a future expiry returns `("ok", ...)`.
- `test_a_changed_letter_is_refused`: altering any part of the token (signature, decision, claim ID, expiry) makes it invalid.
- `test_a_link_signed_with_another_key_is_refused`: a token signed with a different key is invalid.
- `test_a_badly_formed_token_is_refused`: tokens with wrong number of parts, wrong decision, or nonsense are invalid.
- `test_an_expired_link_is_refused`: a token where `now >= expires_at` returns `("expired", ...)`.

---

### FR4: Record the manager's decision (first click wins)

`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` updates the claim's status to `new_status` (either `"approved"` or `"rejected"`) and sets `decided_by` to `"manager"`, but only if the claim's current status is `"manager_review"`. Returns `True` if the row was updated (this click was first), or `False` if the status was already something else (someone decided already).

**The guarded UPDATE:**
```python
cursor = conn.execute(
    "UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'",
    (new_status, "manager", claim_id)
)
return cursor.rowcount == 1
```

The `WHERE` clause checks both `claim_id = ?` and `status = 'manager_review'`. If the status is anything else (already `"approved"`, `"rejected"`, or `"refused"`), the row count is 0, and the function returns `False`.

**Why this enforces "first click wins":**
Two clicks at the same moment both run this UPDATE. The database locks the row during the first UPDATE. When the second UPDATE runs, the status is no longer `"manager_review"` (the first click changed it), so the `WHERE` clause matches zero rows, and the second click changes nothing.

**Do not commit:**
`approvals.py` calls this inside its own transaction and commits afterward. This function only runs the UPDATE and returns the result.

**Test:** The locked tests cover:
- `test_the_first_click_records_the_decision`: the first call with status `"manager_review"` returns `True` and updates the row.
- `test_a_second_click_changes_nothing`: a second call returns `False` and leaves the status unchanged.
- `test_a_claim_that_is_not_waiting_is_never_changed`: if the status is not `"manager_review"`, the function returns `False` without changing anything.

---

## Guardrails

**G1: Signatures use HMAC-SHA256, compared with `hmac.compare_digest`**

HMAC-SHA256 is a cryptographic message authentication code: without the secret key, an attacker cannot forge a valid signature, even if they see thousands of valid tokens. Changing a single character in the token (the claim ID, decision, or expiry) breaks the signature.

Comparing signatures with `hmac.compare_digest` instead of `==` prevents timing attacks. If you compare with `==`, Python stops at the first differing character, so a signature that matches the first 20 characters takes slightly longer to reject than one that fails immediately. An attacker can measure the time and guess each character. `hmac.compare_digest` always compares every character, so the time taken reveals nothing.

**How enforced:** Use `import hmac` and `import hashlib`, call `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()` in `sign()`, and compare with `hmac.compare_digest(computed_sig, provided_sig)` in `check_token()`.

**G2: Check the form before computing the signature**

A malformed token like `"hello"` or `"EXP-0035.pay.1800172800.<signature>"` is rejected immediately without computing its HMAC. This saves CPU time (HMAC is not free) and makes the code clearer: form checks are simple string operations, while signature checks involve cryptography.

**How enforced:** In `check_token()`, split the token and validate the four parts before calling `sign()`. Return `("invalid", "", "")` if any part is wrong.

**G3: Expiry uses `>=`, not `>`**

A token with `expires_at = 1800000000` is expired when checked at `now = 1800000000`. The boundary condition is "at or after": the token expires at the exact second, not one second later. This is safer (expires slightly sooner) and matches the plain-English docstring.

**How enforced:** `if now >= expires_at: return ("expired", claim_id, decision)`.

**G4: First click wins (guarded UPDATE in one query)**

Two clicks at the same moment cannot both succeed. The WHERE clause `status = 'manager_review'` ensures that only the first UPDATE changes a row. Reading the status first, then writing, would have a race: both clicks could read `"manager_review"` before either writes, and both would succeed.

**How enforced:** One UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. Check `cursor.rowcount == 1` to see if a row was changed. Never read the status separately.

**G5: No commit in `record_decision()`**

`approvals.py` manages the transaction: it calls `BEGIN IMMEDIATE`, then `record_decision()`, then updates the `approval_requests` table, then `COMMIT`. If `record_decision()` committed on its own, the `approval_requests` row would not be updated atomically with the claim.

**How enforced:** `record_decision()` runs only `conn.execute("UPDATE ...")` and returns a boolean. No `conn.commit()`.

**G6: Lowercase hex output**

The signature is 64 lowercase hex characters (`0-9`, `a-f`), not uppercase or mixed case. The locked test expects lowercase, and `hexdigest()` returns lowercase by default.

**How enforced:** Call `.hexdigest()` on the HMAC object; do not call `.upper()` or `.lower()` afterward (it is already lowercase).

---

## How each requirement will be tested

**FR1 (sign):**
- `test_the_signature_is_hmac_sha256_in_hex`: the signature of a known payload with a known key matches the expected value, different payloads and keys produce different output, and the output is 64 hex characters.

**FR2 (make_token):**
- `test_a_good_link_works`: the token has the correct form (`claim_id.decision.expiry.signature`) and is accepted by `check_token()`.

**FR3 (check_token):**
- `test_a_good_link_works`: a valid token returns `("ok", claim_id, decision)`.
- `test_a_changed_letter_is_refused`: altering any part makes it invalid.
- `test_a_link_signed_with_another_key_is_refused`: wrong key is invalid.
- `test_a_badly_formed_token_is_refused`: wrong number of parts, wrong decision, or nonsense is invalid.
- `test_an_expired_link_is_refused`: `now >= expires_at` returns `("expired", ...)`.

**FR4 (record_decision):**
- `test_the_first_click_records_the_decision`: first click returns `True` and updates the row.
- `test_a_second_click_changes_nothing`: second click returns `False` and leaves the status unchanged.
- `test_a_claim_that_is_not_waiting_is_never_changed`: a claim with `status != 'manager_review'` is never changed.

**Integration tests (success criteria):**
1. `uv run pytest tests/test_module5.py` passes all tests.
2. `uv run pytest` passes all tests, including earlier modules.
3. `uv run approvals.py list` shows a waiting claim with Approve and Reject links (Sneha's RC-10 from Module 4).
4. `uv run approvals.py decide "<Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".
5. `uv run check.py` passes every line (ruff linter, no warnings).
