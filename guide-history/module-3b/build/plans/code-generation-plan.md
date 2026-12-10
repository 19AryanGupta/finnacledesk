# Code generation plan: Module 3b

## guard.py

- [x] Import `re` for regular expression pattern matching
- [x] Write `refusal_for(text, asker_id)` function:
  - [x] Define regex pattern to match staff IDs: E (case-insensitive) followed by digits
  - [x] Find all staff ID matches in the text
  - [x] Check if any matched ID differs from asker_id (case-insensitive comparison)
  - [x] If another employee's ID found, return dict with title and reason
  - [x] Otherwise return None

## agent.py

- [x] Import required types: `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph
- [x] Import `model_tools` functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `time` for timing tool calls
- [x] Define `AgentState` TypedDict with fields:
  - [x] `conversation`: list (will hold types.Content objects)
  - [x] `steps`: list (will hold step dicts)
  - [x] `ai_calls`: int
  - [x] `input_tokens`: int
  - [x] `output_tokens`: int
  - [x] `total_tokens`: int
  - [x] `tool_results`: list (will hold tool result dicts)
  - [x] `reply`: str
  - [x] `last_model_result`: dict (holds the most recent call_model response)
- [x] Write `model_step(state: AgentState) -> AgentState` function:
  - [x] Get available tools with `await list_tools(session)` (note: will need session from closure)
  - [x] Call the model with `await call_model(state["conversation"], tools)`
  - [x] Append the model's Content to conversation
  - [x] Increment ai_calls by 1
  - [x] Add this call's tokens to input_tokens, output_tokens, total_tokens
  - [x] Append `ai_step(state["ai_calls"], result)` to steps
  - [x] Update reply with the model's text
  - [x] Store the full result in last_model_result
  - [x] Return updated state
- [x] Write `tool_step(state: AgentState) -> AgentState` function:
  - [x] Get tool_calls from state["last_model_result"]
  - [x] For each tool call:
    - [x] Record start time
    - [x] Call the tool with `await call_tool(session, call.name, call.args, asker_id)` (note: will need session and asker_id from closure)
    - [x] Calculate elapsed time
    - [x] Append result to tool_results as `{"name": call.name, "data": result}`
    - [x] Append `tool_step(call.name, result, elapsed)` to steps
    - [x] Build list of (call, result) tuples for tool_reply
  - [x] Create tool reply Content with `tool_reply(calls_and_results)`
  - [x] Append tool reply Content to conversation
  - [x] Return updated state
- [x] Write `should_continue(state: AgentState) -> str` routing function:
  - [x] Get tool_calls from state["last_model_result"]
  - [x] If tool_calls exist AND state["ai_calls"] < MAX_AI_CALLS, return "tools"
  - [x] Otherwise return END
- [x] Write main `answer(session, text, asker_id)` async function:
  - [x] Create inner async model_step and tool_step functions that close over session and asker_id
  - [x] Create StateGraph with AgentState
  - [x] Add "model" node with model_step function
  - [x] Add "tools" node with tool_step function
  - [x] Set "model" as entry point
  - [x] Add conditional edge from "model" using should_continue: "tools" -> "tools", END -> END
  - [x] Add edge from "tools" to "model"
  - [x] Compile the graph
  - [x] Initialize state with user message: `{"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "steps": [], "ai_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "tool_results": [], "reply": "", "last_model_result": {}}`
  - [x] Invoke the graph with initial state
  - [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Verification steps (after code is written)

- [x] Run `uv run pytest tests/test_module3b.py` - all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI/tool calls
- [x] Run `uv run check.py` - all checks pass
