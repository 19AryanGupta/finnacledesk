# Requirement Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails, which exceptions should trigger a retry?

**Options:**
A. Any exception at all (catch `Exception`)
B. Only network and rate-limit errors (like `RuntimeError`, `ConnectionError`)
C. Any exception except `GeminiAPIError` (don't retry our own error)
D. Other (please describe)

**Recommended:** B - Only exceptions that suggest a temporary issue (overload, network) should retry. Programming errors should fail immediately.

[Answer]: D (Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.)

---

## Question 2: Response text extraction
If Gemini's response has no text (empty or missing), what should `call_gemini()` return?

**Options:**
A. Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string
B. Raise `GeminiAPIError` because we expected an answer
C. Return `{"reply": "No response", ...}` with a placeholder message
D. Other (please describe)

**Recommended:** A - Return empty string. The handler can decide what to tell the user. The tokens still count even if the reply is empty.

[Answer]: A

---

## Question 3: Timing the duration
Should `duration` include only the successful call, or all retry attempts?

**Options:**
A. Only the final successful call
B. All attempts including failed retries
C. Other (please describe)

**Recommended:** B - The user cares about total time waited, including retries. This matches real-world latency.

[Answer]: B

---

## Question 4: Retry wait times
The rules say "wait a little longer each time" with tenacity's `wait_exponential(multiplier=1, min=1, max=4)`. Should I use exactly those parameters?

**Options:**
A. Yes, use `multiplier=1, min=1, max=4` exactly as specified
B. Adjust the parameters for faster retries
C. Use a different retry strategy (fixed wait, etc.)
D. Other (please describe)

**Recommended:** A - The rules specify these exact parameters. They give waits of roughly 1s, 2s, 4s.

[Answer]: A or B what you suggest

---

## Question 5: Logging retry attempts
Should `call_gemini()` log when it retries after a failure?

**Options:**
A. Yes, log each retry attempt at INFO level
B. Yes, log at WARNING level since it's an error condition
C. No, stay silent and let tenacity handle it
D. Other (please describe)

**Recommended:** C - The logger is already configured. Tenacity can handle retry logging if needed. Keep the function simple.

[Answer]: C

---

## Question 6: Final error message
When all 3 attempts fail, what message should `GeminiAPIError` contain?

**Options:**
A. "Gemini API failed after 3 attempts"
B. Include the last exception's message: f"Gemini API failed: {last_error}"
C. "Service temporarily unavailable"
D. Other (please describe)

**Recommended:** A - Simple and clear. The handler will convert it to a user-friendly message anyway.

[Answer]: C

---

## Assumptions

1. **API key validation:** I assume `.env` contains a valid `GEMINI_API_KEY`. If it's missing or invalid, the genai.Client will raise an exception, which should not be retried (it's a configuration error, not a temporary failure).

2. **Response structure:** I assume `response.usage_metadata` always exists and has `prompt_token_count`, `candidates_token_count`, and `total_token_count`. The tests confirm this structure.

3. **System instruction format:** I assume `system_instruction` is a plain string, passed directly to `GenerateContentConfig(system_instruction=...)`.

4. **Model availability:** I assume `MODEL_NAME = "gemini-3.5-flash-lite"` is a valid model identifier. If not, that's a configuration error (don't retry).

5. **LangSmith tracing:** I assume the `@traceable` decorator will automatically capture the returned dict's `usage_metadata` field. I won't modify the decorator or add extra tracing code.

6. **Tenacity decorator usage:** I'll apply tenacity's `@retry` decorator to a helper function inside `call_gemini()`, so I can track timing across all attempts manually.
