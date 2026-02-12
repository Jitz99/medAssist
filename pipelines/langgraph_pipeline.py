from typing import TypedDict
from langgraph.graph import StateGraph, END

from agents.generator import generator_agent
from agents.evaluator import evaluator_agent
from agents.optimizer import optimizer_agent


# -----------------------------
# GRAPH STATE
# -----------------------------
class AgentState(TypedDict):
    prompt: str
    provider: str
    draft: str
    feedback: str
    final: str


# -----------------------------
# NODES
# -----------------------------
def generator_node(state: AgentState) -> AgentState:
    draft = generator_agent(
        prompt=state["prompt"],
        provider=state["provider"]
    )
    return {**state, "draft": draft}


def evaluator_node(state: AgentState) -> AgentState:
    feedback = evaluator_agent(
        draft=state["draft"],
        provider=state["provider"]
    )
    return {**state, "feedback": feedback}


def optimizer_node(state: AgentState) -> AgentState:
    final = optimizer_agent(
        draft=state["draft"],
        feedback=state["feedback"],
        provider=state["provider"]
    )
    return {**state, "final": final}


# -----------------------------
# GRAPH DEFINITION
# -----------------------------
def build_langgraph():
    graph = StateGraph(AgentState)

    graph.add_node("generator", generator_node)
    graph.add_node("evaluator", evaluator_node)
    graph.add_node("optimizer", optimizer_node)

    graph.set_entry_point("generator")
    graph.add_edge("generator", "evaluator")
    graph.add_edge("evaluator", "optimizer")
    graph.add_edge("optimizer", END)

    return graph.compile()


# -----------------------------
# EXECUTION HELPER
# -----------------------------
def run_langgraph(prompt: str, provider: str) -> str:
    app = build_langgraph()

    initial_state: AgentState = {
        "prompt": prompt,
        "provider": provider,
        "draft": "",
        "feedback": "",
        "final": "",
    }

    result = app.invoke(initial_state)
    return result["final"]
