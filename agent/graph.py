from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from agent.nodes import node_refine_query, node_search, node_synthesize, node_followup


class AgentState(TypedDict):
    query: str
    output_mode: str
    refined: dict
    search_results: list
    report: str
    steps_log: list
    followup_query: Optional[str]
    followup_answer: Optional[str]
    conversation_context: Optional[str]
    is_followup: bool


def route_after_start(state: AgentState) -> str:
    """Route to followup node or normal research flow."""
    if state.get("is_followup", False):
        return "followup"
    return "refine"


def build_research_graph():
    """Build and compile the LangGraph research agent."""
    graph = StateGraph(AgentState)

    graph.add_node("refine", node_refine_query)
    graph.add_node("search", node_search)
    graph.add_node("synthesize", node_synthesize)
    graph.add_node("followup", node_followup)

    graph.set_conditional_entry_point(
        route_after_start,
        {
            "refine": "refine",
            "followup": "followup"
        }
    )

    graph.add_edge("refine", "search")
    graph.add_edge("search", "synthesize")
    graph.add_edge("synthesize", END)
    graph.add_edge("followup", END)

    return graph.compile()


def run_research(query: str, output_mode: str = "summary") -> dict:
    """Run a fresh research query through the agent."""
    app = build_research_graph()
    initial_state = AgentState(
        query=query,
        output_mode=output_mode,
        refined={},
        search_results=[],
        report="",
        steps_log=[],
        followup_query=None,
        followup_answer=None,
        conversation_context=None,
        is_followup=False
    )
    result = app.invoke(initial_state)
    return result


def run_followup(topic: str, followup_query: str, conversation_context: str) -> dict:
    """Run a follow-up question through the agent."""
    app = build_research_graph()
    initial_state = AgentState(
        query=topic,
        output_mode="summary",
        refined={},
        search_results=[],
        report="",
        steps_log=[],
        followup_query=followup_query,
        followup_answer=None,
        conversation_context=conversation_context,
        is_followup=True
    )
    result = app.invoke(initial_state)
    return result
