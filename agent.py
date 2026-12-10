"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content
    steps: list  # list of step dicts
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # list of {"name": str, "data": any}
    reply: str
    last_model_result: dict  # most recent call_model response


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Get available tools once at the start
    tools = await list_tools(session)
    
    async def model_step_impl(state: AgentState) -> AgentState:
        """Call the model and update state."""
        result = await call_model(state["conversation"], tools)
        
        # Update conversation with model's Content
        conversation = state["conversation"] + [result["content"]]
        
        # Increment AI call count
        ai_calls = state["ai_calls"] + 1
        
        # Add tokens
        usage = result["usage_metadata"]
        input_tokens = state["input_tokens"] + usage["input_tokens"]
        output_tokens = state["output_tokens"] + usage["output_tokens"]
        total_tokens = state["total_tokens"] + usage["total_tokens"]
        
        # Append step
        steps = state["steps"] + [ai_step(ai_calls, result)]
        
        # Update reply
        reply = result["text"]
        
        return {
            "conversation": conversation,
            "steps": steps,
            "ai_calls": ai_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "tool_results": state["tool_results"],
            "reply": reply,
            "last_model_result": result,
        }
    
    async def tool_step_impl(state: AgentState) -> AgentState:
        """Call requested tools and update state."""
        tool_calls = state["last_model_result"].get("tool_calls", [])
        
        calls_and_results = []
        new_tool_results = []
        new_steps = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                elapsed = time.time() - start
                calls_and_results.append((call, result))
                new_tool_results.append({"name": call.name, "data": result})
                new_steps.append(tool_step(call.name, result, elapsed))
            except Exception as e:
                elapsed = time.time() - start
                calls_and_results.append((call, e))
                new_steps.append(tool_step(call.name, e, elapsed))
        
        # Create tool reply Content
        tool_reply_content = tool_reply(calls_and_results)
        conversation = state["conversation"] + [tool_reply_content]
        
        return {
            "conversation": conversation,
            "steps": state["steps"] + new_steps,
            "ai_calls": state["ai_calls"],
            "input_tokens": state["input_tokens"],
            "output_tokens": state["output_tokens"],
            "total_tokens": state["total_tokens"],
            "tool_results": state["tool_results"] + new_tool_results,
            "reply": state["reply"],
            "last_model_result": state["last_model_result"],
        }
    
    def should_continue(state: AgentState) -> str:
        """Route to tools if model requested them and we haven't hit the limit."""
        tool_calls = state["last_model_result"].get("tool_calls", [])
        if tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step_impl)
    graph.add_node("tools", tool_step_impl)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    compiled = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "last_model_result": {},
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
