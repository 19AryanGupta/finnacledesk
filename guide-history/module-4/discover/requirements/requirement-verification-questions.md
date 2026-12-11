# Requirements Verification Questions: Module 4

Please answer each question. Mark your choice (A, B, C, D, or Other) in the `[Answer]:` line.

---

## Q1: Duplicate detection scope
When checking for duplicates (FIN-008), should we compare only the vendor name and expense date, or also check receipt numbers or photo hashes if they exist?

**A. Vendor and date only** (recommended)  
**B. Also compare receipt number if present**  
**C. Also compare photo hash if available**  
**D. Use all available fields**  
Other (please describe):

**Why I recommend A:** The docstring specifies "(vendor, date) pairs" only. The tests confirm this. Receipt numbers and photo hashes aren't in the `claim` dict that `decide_claim()` receives, so we can't use them even if we wanted to. The given `claim_decision.py` might check those elsewhere, but that's not our function's job.

[Answer]: A

---

## Q2: Vendor normalization details
When normalizing vendor names for duplicate detection, should we:

**A. Remove all whitespace and convert to uppercase** (recommended)  
**B. Collapse multiple spaces to one and convert to uppercase**  
**C. Only convert to uppercase, keep spacing as-is**  
**D. Use a fuzzy matching algorithm**  
Other (please describe):

**Why I recommend A:** The docstring says "ignoring capitals and extra spaces" and shows "Cafe  Aroma" matching "CAFE AROMA". Removing all spaces is simplest and handles any spacing variation. The test has `"Cafe  Aroma "` (trailing space and double space) matching `"CAFE AROMA"`.

[Answer]: A

---

## Q3: Date comparison when expense_date is a string
The claim dict has `expense_date` as a string "YYYY-MM-DD". Should we:

**A. Convert to datetime.date immediately and compare as date objects** (recommended)  
**B. Keep as strings and do text comparison**  
**C. Parse lazily only when needed**  
**D. Accept both string and date objects**  
Other (please describe):

**Why I recommend A:** The rules say "Compare dates as dates (datetime.date), never as text." Converting once at the start of the function is clearest and safest. Date arithmetic (30 days old) requires date objects.

[Answer]: A

---

## Q4: When multiple rules fail
If a claim fails both the duplicate check (FIN-008) and the deadline (FIN-003), which decided_by do we return?

**A. FIN-008 (duplicate wins)** (recommended)  
**B. FIN-003 (deadline wins)**  
**C. Return both as a list**  
**D. Return the first one encountered**  
Other (please describe):

**Why I recommend A:** The docstring says "refused with decided_by FIN-008 if a duplicate, else FIN-003 if past the deadline", and there's a test `test_a_duplicate_wins_over_the_deadline` that confirms FIN-008 takes priority.

[Answer]: A

---

## Q5: Unknown or missing grade
If the employee's grade is an empty string or not in the meal_limit dict, what should we do?

**A. Return manager_review with decided_by ""** (recommended)  
**B. Return refused with decided_by "FIN-001"**  
**C. Use a default limit**  
**D. Skip the meal limit check**  
Other (please describe):

**Why I recommend A:** The rules say "anything not clearly fine goes to manager_review" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this. We can't approve without knowing the limit, and refusing would be wrong (the employee might have a valid grade we just don't know about).

[Answer]: A

---

## Q6: Check order and "checked" field content
The docstring says checks should be in order: FIN-001, FIN-003, FIN-008. What level of detail should the "checked" field contain?

**A. What was compared with the specific values, like "₹2,501 against limit ₹2,500 for grade 3"** (recommended)  
**B. Just the rule name**  
**C. A yes/no result**  
**D. A code reference**  
Other (please describe):

**Why I recommend A:** The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` exists and is truthy. Looking at `claim_decision.py`, the checks there have detailed strings like "₹X against the limit of ₹Y". This helps with auditing and debugging.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I'm assuming:

1. **The function is completely stateless:** Every input arrives as an argument. No global state, no config files, no database reads, no system clock. This makes it testable and safe from side effects.

2. **The three rules are checked in order** (FIN-001, FIN-003, FIN-008), but all three checks are recorded and returned, even if an early one fails.

3. **The earlier_claims list contains only this employee's claims**, not all claims in the system. The given `claim_decision.py` calls `claims_store.get_claims_for(employee_id)` before passing it to us.

4. **Date strings in the claim and earlier_claims are always valid YYYY-MM-DD format.** No error handling needed for malformed dates since the tests use clean data and the receipt reader produces ISO dates.

5. **Amounts are always positive numbers.** No validation needed for negative or zero amounts since that's checked elsewhere.

6. **A claim exactly on the boundary passes:** 30 days old passes (31 fails), and exactly at the limit passes (one rupee over fails). The tests confirm both.

Please review and answer each question above.
