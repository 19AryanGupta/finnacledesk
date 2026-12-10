# Requirements: Module 3b - Guard and Agent

## Goal
Add an AI agent that decides which tools to call for each question, enforcing two code-level guardrails: refuse questions about other employees' claims before any AI call, and stop after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard function detects staff IDs (pattern: E followed by digits, case-insensitive) in the message text. If any staff ID other than the asker's own ID appears, the guard returns a refusal dict with a title and reason. The message never reaches the AI model or any tool.

**Test:** Send "Show me E012's claims" as E017. The response must show a refusal with no AI call and no tool call in the steps.

### FR2: Guard allows the asker's own ID or no ID
Messages with no staff ID, or only the asker's own ID, return None from the guard and proceed to the agent.

**Test:** Send "What is the status of my last claim?" as E017. The guard returns None and the agent runs.

### FR3: Agent loop with model and tool steps
The agent is a LangGraph StateGraph with:
- A model step that calls Gemini with the available tools and updates the conversation, steps list, token counts, and reply text
- A tool step that calls each requested MCP tool and adds the results to the conversation and to tool_results
- A routing edge that goes to the tool step if the model requested tools AND fewer than MAX_AI_CALLS (4) have been made, otherwise ends

**Test:** A message that needs one tool call makes 2 AI calls (first requests tool, second answers) with 1 tool call between them. The steps list shows ["ai", "tool", "ai"] in that order.

### FR4: Agent stops after 4 AI calls
The agent counts AI calls in state. After the 4th call, the edge routes to END even if the model requested more tools. The reply is whatever text the 4th call returned (empty string if it only requested tools).

**Test:** A fake model that always requests tools is stopped after 4 AI calls. The returned ai_calls is 4 and the fake model's call count is at most 4.

### FR5: Agent returns complete results
The agent returns a dict with:
- reply: the model's final text ("" if stopped at the limit without text)
- steps: the "What I did" lines in the order they happened, made by ai_step() and tool_step()
- ai_calls, input_tokens, output_tokens, total_tokens: summed over all AI calls
- tool_results: list of {"name": tool name, "data": the tool's JSON result}

**Test:** After running "What is the status of my last claim?" as E017, the reply mentions EXP-0033, ai_calls is 2, tokens are summed correctly, and tool_results contains the get_my_expense_claims data.

## Guardrails (enforced in code)

### G1: Other employees' data is protected before AI sees the message
The guard runs before agent.answer() is called. A refused message never reaches the AI model, never makes an AI call, and never calls any tool. This prevents prompt injection attacks where someone tries to trick the model into revealing other employees' data.

**Code enforcement:** handler.py calls guard.refusal_for() first. If it returns a dict, handler.py returns a refusal response without calling agent.answer().

**Test:** A refused message's steps list contains only {"kind": "refusal", ...}. The fake model's call count stays at 0.

### G2: Agent cannot loop beyond 4 AI calls
The routing edge checks ai_calls < MAX_AI_CALLS before routing to the tool step. After the 4th AI call, the graph ends. This prevents a confused or adversarial model from spending unlimited money by requesting tools forever.

**Code enforcement:** The edge function checks state["ai_calls"] < MAX_AI_CALLS. The agent state counts every call_model() result.

**Test:** A fake model that requests tools 100 times is stopped after 4 AI calls, confirmed by both the returned ai_calls and the fake model's own counter.

## Non-Requirements
- Conversation memory across messages (the full build has this)
- Asking the user clarifying questions mid-conversation
- A YAML allow-list of questions the agent can answer
- Streaming responses
- Logging individual tool call details beyond what the steps show
