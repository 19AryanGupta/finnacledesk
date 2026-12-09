# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What:** Fill in the body of `call_gemini(message_text, system_instruction)`

**Why:** This is the only deliverable for Module 1. The function signature, imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator are already in place.

**Changes:**
- Create a helper function decorated with `@retry` from tenacity to handle the actual Gemini API call with automatic retries
- In `call_gemini()`, record the start time, call the helper, and calculate total duration
- Extract the response text using `response.text`, defaulting to empty string if missing
- Read token counts from `response.usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)
- Return a dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, raise `GeminiAPIError("Service temporarily unavailable")`

## Tests to Write

No new test files. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer()` - verifies the answer comes back
- `test_it_returns_the_real_token_counts()` - checks token counts match response
- `test_it_sends_the_question_and_the_instruction()` - verifies correct parameters sent
- `test_it_reports_how_long_the_call_took()` - checks duration is a number
- `test_a_failure_is_retried()` - checks retries work
- `test_it_gives_up_after_three_attempts()` - checks max 3 attempts
- `test_live_gemini_answers()` - live test (skipped by default)

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts
3. `uv run check.py` - all 7 checks pass
4. Manual test: POST to `http://127.0.0.1:8000/api/chat` via the chat page

## What Will Not Be Done

- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, or files in `ui/`
- No changes to `tests/test_module1.py` (locked)
- No new test files (the existing tests are sufficient)
- No changes to `pyproject.toml` dependencies or versions
- No changes to the `@traceable` decorator or its parameters
- No logging added (keeping the function simple as per requirements)
- No validation of API key format or model name (let genai.Client handle that)
- No special handling for different exception types (retry any exception from the API call)

## Implementation Approach

The implementation will use a nested function pattern:
1. An inner helper function handles the actual Gemini call and is decorated with `@retry`
2. The outer `call_gemini()` function tracks timing, calls the helper, and formats the response
3. This keeps timing accurate (includes all retries) while keeping retry logic clean

The retry decorator will use:
- `stop_after_attempt(3)` - maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` - wait ~1s, then ~2s between attempts
- `retry_error_callback` to raise `GeminiAPIError` when all attempts fail
