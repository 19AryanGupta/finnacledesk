# Execution Plan - Module 3a

## Files to Change

**1. `finnacle_mcp_server/server.py`** - Add the `get_my_expense_claims` tool
   - Add an empty Pydantic input model `GetMyExpenseClaimsInput` (no fields)
   - Add the `@mcp.tool()` decorated function `get_my_expense_claims`
   - Inside the function:
     - Get the asker ID using the existing `asker_id_from(ctx)` helper
     - Raise `ValueError` if asker_id is None, with message mentioning "asker"
     - Read `data/expense_claims.csv` using Python's csv module
     - Filter rows where `employee_id` matches the asker_id
     - Sort by `expense_date` descending (newest first)
     - Convert each row to a dict with appropriate types (amount as int)
     - Return as JSON string using `json.dumps()`
     - Log the call to `logger.info()` (stderr), never print to stdout

## Tests to Run

**During development:**
1. `uv run pytest tests/test_module3a.py` - All 7 tests must pass

**Final verification (success criteria):**
1. `uv run pytest tests/test_module3a.py` - Confirm all tests pass
2. `uv run tools_check.py --as E017` - Should show only EXP-0033
3. `uv run tools_check.py --as E012` - Should show EXP-0031 and EXP-0027 (in that order)
4. `uv run check.py` - All checks must pass

**Note:** The chat page route test is not applicable yet because Module 3b (the agent) hasn't been built. The tool will be tested only through direct MCP calls.

## What We Will Not Do

- **Not changing** `mcp_runtime.py`, `handler.py`, or any other files except `server.py`
- **Not modifying** the locked test file `tests/test_module3a.py`
- **Not adding** caching or optimization of CSV reading (acceptable to read on every call for this learning module)
- **Not validating** CSV data quality (dates, amounts, field completeness) - assuming well-formed synthetic data
- **Not adding** filtering by status, date range, or amount - return all claims for the employee
- **Not building** the agent that decides when to call this tool (that's Module 3b)
- **Not testing** through the web UI chat page (the agent isn't ready)

## Work Estimate

This is one small unit of work: adding one tool function following an existing pattern (`search_handbook`). Estimated time: one development iteration.
