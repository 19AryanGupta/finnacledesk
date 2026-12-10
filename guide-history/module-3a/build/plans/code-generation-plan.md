# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Read the current `finnacle_mcp_server/server.py` to understand the exact location and pattern

- [x] **Step 2:** Create the Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields (empty class body or just `pass`)

- [x] **Step 3:** Write the `@mcp.tool()` decorated function signature: `def get_my_expense_claims(ctx: Context) -> str:`
  - Note: No parameters beyond `ctx` because the tool accepts no inputs

- [x] **Step 4:** Write the docstring describing what the tool returns, field formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input

- [x] **Step 5:** Get the asker ID using `asker_id = asker_id_from(ctx)`

- [x] **Step 6:** Add error handling: `if not asker_id: raise ValueError("No asker ID provided in request metadata")`

- [x] **Step 7:** Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 8:** Read the CSV file at `data/expense_claims.csv`:
  - Use `csv.DictReader` to read rows as dictionaries
  - Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to get correct path relative to server.py

- [x] **Step 9:** Filter claims: keep only rows where `row["employee_id"] == asker_id`

- [x] **Step 10:** Convert filtered rows to list of dicts with correct types:
  - Convert `amount` field from string to int
  - Keep all 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
  - Note: `decided_by` may be empty string in CSV for pending claims

- [x] **Step 11:** Sort the claims by `expense_date` in descending order (newest first)

- [x] **Step 12:** Return the result as JSON string using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 13:** Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass

- [x] **Step 14:** Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033

- [x] **Step 15:** Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 then EXP-0027

- [x] **Step 16:** Run `uv run check.py` and verify all checks pass

## Notes

- Import `csv` and `Path` (from pathlib) at the top of the file if not already imported
- Follow the existing code style and formatting in server.py
- Use the existing `asker_id_from()` helper function - don't reimplement it
- Log to `logger` (stderr), never use `print()` (stdout)
