# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Inside `call_gemini()`, define a nested helper function `_make_api_call()` that:
  - Takes no parameters (uses closure to access `message_text` and `system_instruction`)
  - Creates the Gemini client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Calls `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
  - Returns the response object
- [x] Decorate `_make_api_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`

**Why this approach:** The nested function keeps the retry logic separate from timing logic. By using `reraise=True`, tenacity will raise the last exception after 3 failed attempts, which we can catch and convert to `GeminiAPIError`.

### Step 2: Implement timing and error handling
- [x] At the start of `call_gemini()`, record the start time: `start_time = time.time()`
- [x] Wrap the call to `_make_api_call()` in a try-except block:
  - Try: call `response = _make_api_call()`
  - Except any `Exception`: raise `GeminiAPIError("Service temporarily unavailable")`
- [x] After getting the response, calculate duration: `duration = time.time() - start_time`

**Why this approach:** Timing starts before any attempts and ends after success (or final failure), capturing the total time including retries. The try-except converts any exception to our custom error type.

### Step 3: Extract response data
- [x] Get the reply text: `reply = getattr(response, "text", "")` to safely handle missing text
- [x] Get usage metadata from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why this approach:** `getattr()` with a default prevents crashes if `text` is missing. Direct attribute access to `usage_metadata` fields matches what the tests expect.

### Step 4: Return the result
- [x] Build and return the result dict with three keys:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why this structure:** The handler expects exactly these keys and structure. LangSmith's `@traceable` decorator reads `usage_metadata` to calculate cost.

### Step 5: Verify implementation
- [x] Run `uv run pytest tests/test_module1.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify it prints a reply with token counts
- [x] Run `uv run check.py` and confirm all 7 checks pass
