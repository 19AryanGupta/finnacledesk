# Requirements - Module 3a: Get My Expense Claims Tool

## Goal

Add a secure MCP tool `get_my_expense_claims` to the FinnacleDesk server that returns an employee's own expense claims as JSON, sorted newest first. The tool enforces the critical security rule: an employee must never see another employee's claims, regardless of how a question is worded. The tool achieves this by reading who is asking from the system's request metadata (set securely by the desk), not from the AI model's arguments.

## Functional Requirements

**FR1: Return only the asker's claims**
The tool returns a JSON list of expense claims belonging to the employee whose ID is in the request's `_meta.asker_id`. Each claim includes all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as a number in rupees), `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` both pass.

**FR2: Sort newest first**
Claims are sorted by `expense_date` in descending order (most recent date first).

**Test:** `uv run tools_check.py --as E012` shows EXP-0031 before EXP-0027 (since 2026-12-02 is after 2026-11-20).

**FR3: Accept no inputs**
The tool's input schema has no fields. The AI model cannot pass an employee ID or any other parameter. This prevents the model from attempting to request another employee's data.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, confirming the input schema has no properties.

**FR4: Handle unknown employees gracefully**
If the asker's employee ID is not found in the claims CSV (or the employee has no claims), return an empty JSON list `[]`.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes for employee ID "E999".

**FR5: Clear tool description**
The tool's docstring describes what it returns (a JSON list of expense claims with field details), the date and amount formats, and that it takes no input.

**Test:** Manual review of the tool's description in `server.py` confirms it explains the output format for the AI model.

## Guardrails

**G1: Asker identity from system only**
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta object is set by `mcp_runtime.py` before the model writes any tool arguments. The model has no way to influence who is asking.

**Code enforcement:** The tool implementation uses `asker_id_from(ctx)` helper function (already present in the file), which reads from meta, not from tool parameters.

**Test:** Code review confirms no input parameter accepts an employee ID.

**G2: Refuse calls with no asker**
If the request's `_meta.asker_id` is None or missing, the tool raises an error with a message stating the asker is missing. This prevents any call that bypasses the desk's authentication.

**Code enforcement:** Check `if not asker_id: raise ValueError("...")` before reading the CSV.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, checking that the error mentions "asker".

**G3: No logging to stdout**
All logging uses `logger` (which writes to stderr by default), never `print()`. The MCP protocol uses stdout for JSON-RPC messages; any stray output breaks the connection.

**Code enforcement:** Use `logger.info()` or `logger.debug()` for any logging, following the existing `search_handbook` pattern.

**Test:** Manual code review confirms no print() statements in the new tool.

## Summary

This module adds one tool with zero inputs and strong security: the desk tells the tool who is asking through a channel the AI model cannot touch. The tool returns only that employee's claims, newest first, as JSON. If no asker is provided, the call fails immediately.

**Word count:** ~600 words (acceptable for a module with one focused deliverable and critical security requirements that need explanation).
