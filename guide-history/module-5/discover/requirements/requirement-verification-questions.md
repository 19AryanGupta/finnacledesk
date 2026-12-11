# Requirement Verification Questions: Module 5

## Q1: Token format validation order
When `check_token()` validates a token, should it check the signature before or after checking that the form is correct (four parts, correct patterns for claim ID, decision, expiry, signature)?

**Options:**
- A. Check form first, then signature (reject malformed tokens quickly without computing HMAC)
- B. Check signature first, then form (signature is the main security concern)
- C. Check both together in one pass
- D. Other (please describe)

**Recommended:** A — checking the form first avoids wasting computation on nonsense input like "hello" or tokens with wrong number of parts.

**Reason:** A malformed token cannot possibly have a valid signature, so rejecting it early is both faster and clearer in the code.

[Answer]: A

---

## Q2: Expiry boundary condition
The docstring says the token is expired when `now` is "at or after" the expiry. Should the check be `now >= expiry` or `now > expiry`?

**Options:**
- A. `now >= expiry` (a token expires at the exact second of its expiry timestamp)
- B. `now > expiry` (a token is still valid during its expiry second)
- C. Either works, your choice
- D. Other (please describe)

**Recommended:** A — `now >= expiry` matches the plain-English meaning of "at or after" and is the safer choice (expires slightly earlier rather than later).

**Reason:** The docstring explicitly says "at or after", and the locked test `test_an_expired_link_is_refused` confirms that a token with `expires_at = NOW` should be expired when checked at time `NOW`.

[Answer]: A

---

## Q3: Empty or whitespace-only tokens
How should `check_token()` handle `""`, `"   "`, or `None` passed as the token?

**Options:**
- A. Return `("invalid", "", "")` immediately
- B. Let the form check catch it naturally (splitting on "." will not give four parts)
- C. Raise an exception
- D. Other (please describe)

**Recommended:** B — the form check handles it cleanly without special-casing empty input.

**Reason:** Simpler code. If you split `"".strip()` on ".", you get `['']` (one part), which fails the four-part check.

[Answer]: A (if it does not break anything, and will not logically affect it, then A should be followed. Otherwise if i am wrong please flag me and advocate for option B)

---

## Q4: Claim ID pattern strictness
The docstring says "claim IDs look like EXP-0035". Should `check_token()` validate that the claim ID matches this exact pattern, or accept any claim ID as long as the signature matches?

**Options:**
- A. Validate the pattern `EXP-` followed by digits (reject tokens with claim IDs like "ABC-999")
- B. Accept any claim ID as long as the signature is valid (the signature proves it came from us)
- C. Accept any non-empty claim ID
- D. Other (please describe)

**Recommended:** A — the locked test `test_a_badly_formed_token_is_refused` checks that tokens not matching the form are refused.

**Reason:** Explicit validation of the form is clearer and catches mistakes early. The pattern `EXP-\d+` is what the system uses.

[Answer]: A

---

## Q5: Decision value validation
The token's decision part must be "approve" or "reject". Should this check happen before or after signature validation?

**Options:**
- A. As part of the form check, before signature validation
- B. After signature validation (signature first, then check the decision)
- C. Doesn't matter, as long as it happens
- D. Other (please describe)

**Recommended:** A — consistent with checking the form first (Q1).

**Reason:** If the decision is "pay" or "maybe", the token is malformed regardless of signature.

[Answer]: A

---

## Q6: Signature comparison timing safety
The instructions say to use `hmac.compare_digest()` instead of `==` to compare signatures. Should the two arguments to `compare_digest` be both strings, both bytes, or does it matter?

**Options:**
- A. Both strings (hex signature from token, hex signature computed)
- B. Both bytes (decode hex to bytes first)
- C. Either works, as long as both arguments have the same type
- D. Other (please describe)

**Recommended:** C — `hmac.compare_digest` accepts both, as long as the types match. Using strings (hex) is simpler because `sign()` returns hex.

**Reason:** The locked test expects `sign()` to return 64 hex characters, so comparing the hex strings directly is simplest.

[Answer]: C

---

## Assumptions

I'm assuming:

1. **The signature covers only the first three parts** (`claim_id.decision.expiry`), not the fourth part (the signature itself). The docstring confirms this.

2. **The expiry timestamp is in UTC seconds since epoch**, matching Unix timestamps. The docstring says "seconds since 1970, UTC".

3. **`record_decision()` does not commit** because `approvals.py` manages the transaction. The docstring and the instructions both say this.

4. **A claim with `status != 'manager_review'` returns False** from `record_decision()` without changing anything. This includes claims that were already decided, refused by rules, or approved automatically.

5. **The WHERE clause for the guarded UPDATE is `status = 'manager_review'`** only. I will not add other conditions like checking the claim_id exists, because the foreign key constraint in `approval_requests` table already ensures the claim exists.

6. **Signature hex should be lowercase**, based on the locked test `test_the_signature_is_hmac_sha256_in_hex` which shows lowercase output and the docstring which says "lower-case hexadecimal characters".

If any of these assumptions is wrong, please correct me before I write the full requirements.
