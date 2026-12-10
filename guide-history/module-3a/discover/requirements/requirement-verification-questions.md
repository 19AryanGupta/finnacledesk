# Requirement Verification Questions - Module 3a

## Question 1: Empty result handling
When an employee has no expense claims in the CSV (or an unknown employee ID is used), what should the tool return?

**Options:**
- A. An empty JSON list `[]` **(RECOMMENDED)** - Consistent with "no claims found", simplest for the AI model to handle
- B. An error message saying "No claims found for this employee"
- C. `null` value
- D. Other (please describe)

**Why A is recommended:** The tests show `claims_for("E999")` expects an empty list. This is the simplest and most consistent behavior.

**[Answer]:** A

---

## Question 2: CSV reading error handling
If `data/expense_claims.csv` is missing or cannot be read, what should happen?

**Options:**
- A. Raise an exception that tells what went wrong **(RECOMMENDED)** - Makes debugging easier
- B. Return an empty list (treating it like "no claims")
- C. Log the error and return an error message as JSON
- D. Other (please describe)

**Why A is recommended:** File system errors should not be hidden. If the data file is missing, that's a setup problem that needs to be fixed, not silently ignored.

**[Answer]:** A

---

## Question 3: Date field format in CSV
The CSV has dates like "2026-12-07". Should the tool validate these dates before returning them?

**Options:**
- A. Return dates exactly as they appear in the CSV, no validation **(RECOMMENDED)** - Simple and fast; the CSV is trusted synthetic data
- B. Parse each date to verify it's valid YYYY-MM-DD format, raise error if not
- C. Convert dates to a different format for the response
- D. Other (please describe)

**Why A is recommended:** The CSV is synthetic test data under our control. The tests expect dates exactly as "2026-12-07". Adding validation adds complexity without real benefit here.

**[Answer]:** A

---

## Question 4: Amount field format
The CSV has amounts like "650" and "1840". How should these be returned in the JSON?

**Options:**
- A. As numbers (integers) **(RECOMMENDED)** - Easier for the AI model to reason about and compare
- B. As strings "650", "1840" to match CSV exactly
- C. As formatted strings with currency symbol "₹650"
- D. Other (please describe)

**Why A is recommended:** The description says "amounts in rupees", and JSON naturally supports numbers. Keeping them as numbers makes calculations and comparisons easier for the AI model.

**[Answer]:** A

---

## Question 5: CSV field validation
Should the tool validate that every row in the CSV has all required fields (claim_id, employee_id, expense_date, etc.)?

**Options:**
- A. No validation - assume the CSV is well-formed **(RECOMMENDED)** - Simpler and faster; this is controlled test data
- B. Check each row has all 9 fields, skip rows that don't
- C. Check each row, raise an error if any field is missing
- D. Other (please describe)

**Why A is recommended:** The CSV is synthetic test data we control. Adding validation adds complexity. If a real data quality issue emerges, we can add validation then.

**[Answer]:** A

---

## Assumptions

Based on the task description, existing code, and test file, I'm making these assumptions:

1. **CSV structure is stable:** The CSV has exactly these columns in order: `claim_id,employee_id,expense_date,vendor,category,amount,status,decided_by,submitted_on`

2. **All CSV rows have all fields:** No missing fields or partial rows in the synthetic data

3. **Employee ID matching is exact:** "E017" only matches "E017", case-sensitive string comparison

4. **Newest first means by expense_date:** Sort by the `expense_date` column descending (most recent date first), not by `submitted_on` or `claim_id`

5. **The tool runs on every call:** No caching of CSV data; each call reads the file fresh (acceptable for a learning project with small data)

6. **Path to CSV is relative:** The CSV is at `data/expense_claims.csv` relative to the project root (where the MCP server runs)

Please confirm these assumptions are correct, or tell me what needs to change.
