from typing import TypedDict, Any
from .agents import calling_agent, detail_agent, decision_agent

class AgentState(TypedDict, total=False):
    customer_id: str
    keypad_input: str | None
    customer_text: str
    call: Any
    details: Any
    decision: str
    reason: str
    human_handoff: bool

def _calling(state):
    return {"call": calling_agent(state["customer_id"], state.get("keypad_input"))}

def _detail(state):
    return {"details": detail_agent(state.get("customer_text", ""))}

def _decision(state):
    decision, reason, handoff = decision_agent(state["call"], state.get("details"))
    return {"decision": decision, "reason": reason, "human_handoff": handoff}

def build_graph():
    from langgraph.graph import StateGraph, START, END
    graph = StateGraph(AgentState)
    graph.add_node("calling_agent", _calling)
    graph.add_node("detail_agent", _detail)
    graph.add_node("decision_agent", _decision)
    graph.add_edge(START, "calling_agent")
    graph.add_conditional_edges(
        "calling_agent",
        lambda s: "detail_agent" if s["call"].outcome in ("confirmed", "reschedule_requested") else "decision_agent",
        {"detail_agent": "detail_agent", "decision_agent": "decision_agent"}
    )
    graph.add_edge("detail_agent", "decision_agent")
    graph.add_edge("decision_agent", END)
    return graph.compile()

def run_workflow(customer_id: str, keypad_input: str | None, customer_text: str = ""):
    initial = {"customer_id": customer_id, "keypad_input": keypad_input, "customer_text": customer_text}
    try:
        return build_graph().invoke(initial)
    except ImportError:
        # This fallback keeps local evaluation possible if requirements have not yet been installed.
        state = _calling(initial)
        state.update(initial)
        if state["call"].outcome in ("confirmed", "reschedule_requested"):
            state.update(_detail(state))
        state.update(_decision(state))
        return state
