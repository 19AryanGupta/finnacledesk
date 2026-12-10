# Requirement verification questions: Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs in a message, should the guard only match the exact pattern E followed by digits (like E012, e012), or should it also catch variations like "E 012", "E-012", or partial matches like "E12"?

**Options:**
- A) Only exact pattern: letter E (case-insensitive) immediately followed by digits
- B) Allow spaces and hyphens between E and the digits  
- C) Match any E followed by 2 or more digits in any format
- D) Other (please describe)

**Recommended:** A - The test file shows "E012" and "e012" as examples, suggesting the standard format is E followed directly by digits with no separators.

[Answer]: A

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (for example "Compare E012's claims with E015's"), should the guard:

**Options:**
- A) Refuse if ANY staff ID other than the asker's appears
- B) Refuse only if ALL staff IDs are different from the asker's
- C) Allow if the asker's ID is among those mentioned
- D) Other (please describe)

**Recommended:** A - The guardrail is about protecting other employees' data, so any mention of another employee's ID should trigger refusal.

[Answer]: A

## Question 3: Agent loop termination
When the agent reaches MAX_AI_CALLS (4 calls), should it:

**Options:**
- A) Return whatever reply text the model gave in the 4th call, even if the model asked for more tools
- B) Return an empty reply "" if the 4th call requested tools (since the model didn't finish)
- C) Return a system message like "I need more steps to answer this"
- D) Other (please describe)

**Recommended:** B - The test expects `reply: ""` when stopped at the limit, and the success criteria don't mention a system message.

[Answer]: D (Option B, but on the frontend an appropriate response should still be shown)

## Question 4: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
- A) conversation (list of Content), steps (list of dicts), ai_calls (int), tokens (dict), tool_results (list), reply (str)
- B) Only the minimum: messages (list), and compute everything else in the return
- C) Match exactly what the tests expect in the return dict
- D) Other (please describe)

**Recommended:** A - The state needs to track the conversation for Gemini, accumulate steps in order, count AI calls for the limit, sum tokens, collect tool results, and capture the final reply.

[Answer]: A

## Question 5: Edge routing logic
After a model step, the routing edge should go to the tool step if:

**Options:**
- A) The model returned any tool_calls AND ai_calls < MAX_AI_CALLS
- B) The model returned tool_calls, regardless of ai_calls (let the model step enforce the limit)
- C) The model returned tool_calls AND ai_calls < MAX_AI_CALLS, otherwise go to END
- D) Other (please describe)

**Recommended:** C - The edge checks both conditions: tools were requested and we haven't hit the limit. This prevents the 5th call from happening.

[Answer]: C

## Question 6: Tool step behavior with multiple tool calls
If the model requests multiple tools in one response (for example both search_handbook and get_my_expense_claims), should the tool step:

**Options:**
- A) Call all requested tools and return all results together
- B) Call only the first tool requested
- C) This won't happen in this module (Gemini typically calls one tool at a time)
- D) Other (please describe)

**Recommended:** A - The code should handle multiple tool calls robustly, even if Gemini usually requests one at a time. The model_tools helpers support this pattern.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** Based on the test cases and existing data, staff IDs follow the pattern: capital letter E followed by exactly 3 digits (E012, E017). The guard will match case-insensitively.

2. **Guard runs first:** The handler.py already calls guard.refusal_for() before agent.answer(), so the guard never sees the MCP session.

3. **LangGraph version:** Using langgraph 1.2.16 as pinned in pyproject.toml.

4. **Tool execution:** All tool calls happen through model_tools.call_tool(), which already passes asker_id in _meta, so the MCP server enforces data access control.

5. **Reply content:** The agent returns the model's text response as-is; handler.py adds citations afterward.

6. **Token tracking:** Each AI call's usage_metadata gets summed across all calls in the conversation.
