# Execution plan: Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regular expression to find staff IDs in the message text (pattern: E followed by digits, case-insensitive)
- If any staff ID other than asker_id is found, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a TypedDict for the agent state with: conversation (list of Content objects), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), reply (str), last_model_result (dict to hold the most recent call_model response)
- Create a LangGraph StateGraph with two nodes:
  - `model_step`: calls `list_tools()` and `call_model()`, updates conversation with the model's Content, increments ai_calls, adds tokens, appends an ai_step, and stores the reply text
  - `tool_step`: for each tool_call in the last model result, calls `call_tool()`, collects results, appends tool_steps, and adds a tool_reply Content to the conversation
- Add a conditional edge from `model_step`: if tool_calls exist and ai_calls < MAX_AI_CALLS, route to `tool_step`; otherwise END
- Add an edge from `tool_step` back to `model_step`
- Set `model_step` as the entry point
- Compile the graph, initialize state with the user's message, and invoke it
- Return the final state as a dict with reply, steps, ai_calls, tokens, and tool_results

## Tests to run

1. `uv run pytest tests/test_module3b.py` - all tests must pass, including:
   - Guard refuses other employees' IDs
   - Guard allows the asker's own ID or no ID
   - A refused message makes no AI call and no tool call
   - Agent calls tools then answers
   - Steps are in order
   - Tokens are summed correctly
   - Agent stops after 4 AI calls
   - Two messages in a row through the chat route

2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001

3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033

4. `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI or tool call

5. `uv run check.py` - all checks must pass

## What we will NOT do

- Add conversation memory (keeps context from earlier messages in the session)
- Implement a mechanism for the agent to ask the user clarifying questions
- Create a YAML allow-list that filters questions by topic
- Add streaming of responses as they're generated
- Modify any of the given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)
- Create additional test files (the locked tests are sufficient for this module)
