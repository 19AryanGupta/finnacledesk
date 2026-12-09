# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send user questions to Google's Gemini API and return the answer with accurate token counts and timing. The function must handle temporary failures with automatic retries, ensuring the help desk responds reliably even when the API is busy.

## Functional Requirements

### FR1: Send question to Gemini and return answer
`call_gemini()` must:
- Create a Gemini client with the API key from the environment: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the constant already defined)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's instructions)
- Extract the answer text from `response.text`, returning an empty string if the response has no text
- Return a dict with three keys: `reply`, `usage_metadata`, and `duration`

**Test:** `test_it_returns_the_answer()` and `test_it_sends_the_question_and_the_instruction()` verify the answer comes back and the correct parameters are sent.

### FR2: Report accurate token counts
`call_gemini()` must read token counts from `response.usage_metadata` and return them under the `usage_metadata` key as a dict with:
- `input_tokens`: from `usage_metadata.prompt_token_count`
- `output_tokens`: from `usage_metadata.candidates_token_count`
- `total_tokens`: from `usage_metadata.total_token_count`

These counts determine the cost shown in LangSmith. Never estimate or invent them.

**Test:** `test_it_returns_the_real_token_counts()` checks that the returned counts match the response exactly.

### FR3: Report total duration
`call_gemini()` must measure the time from the start of the first attempt to the end of the successful call (or final failure), including all retry waits. Return this as a number (int or float) in seconds under the `duration` key.

**Test:** `test_it_reports_how_long_the_call_took()` checks that duration is a non-negative number.

### FR4: Retry on failure
If `generate_content()` raises any exception, `call_gemini()` must:
- Wait 1 second, then try again
- If that fails, wait 2 seconds, then try a third time
- If all 3 attempts fail, raise `GeminiAPIError("Service temporarily unavailable")`

Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried()` checks that a single failure is retried and succeeds. `test_it_gives_up_after_three_attempts()` checks that after 3 failures, the function raises `GeminiAPIError` and does not attempt a fourth call.

## Guardrails

### GR1: API key security
The Gemini API key must:
- Be read only from the `GEMINI_API_KEY` environment variable (loaded from `.env` by the existing `load_dotenv()` call)
- Never be printed to the console, logged, or written into any file
- Never appear in git commits

**Enforcement:** Code reads the key with `os.getenv("GEMINI_API_KEY")` and passes it directly to `genai.Client()`. The key check in the Finish stage scans staged files for key patterns and must find nothing.

### GR2: Preserve tracing
The existing `@traceable` decorator on `call_gemini()` must remain unchanged. It sends the returned dict (including `usage_metadata`) to LangSmith to track tokens and cost. Any code added to `call_gemini()` must not interfere with this decorator.

**Enforcement:** Do not modify or move the `@traceable` line. Return the dict structure that LangSmith expects.

### GR3: Do not modify given files
Only `gemini_client.py` may be changed, and only the body of `call_gemini()`. The locked test file `tests/test_module1.py` and the given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) must not be edited.

**Enforcement:** Code review before commit. The execution plan lists only `gemini_client.py` as changing.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs 7 tests with a fake Gemini client. All must pass. The live test (marked `@pytest.mark.live`) is skipped unless `RUN_LIVE=1`.

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question to Gemini and prints the response JSON. The `usage` field must show non-zero token counts.

3. **Full system check:** `uv run check.py` runs 7 checks including a live Gemini call. All must print `PASS`.

4. **Manual test:** Send a message through the chat page at `http://127.0.0.1:8000/` and verify the reply appears with token counts displayed below it.
