from typing import TypedDict, List
from langgraph.graph import StateGraph, END


# Общее состояние, которое видят все узлы графа
class AgentState(TypedDict):
    query: str
    search_results: List[str]
    summary: str
    key_points: List[str]


def search_node(state: AgentState) -> AgentState:
    # здесь вызывается внешний поиск / инструмент
    results = run_search(state["query"])
    return {**state, "search_results": results}


def summarize_node(state: AgentState) -> AgentState:
    summary = llm_summarize(state["search_results"])
    return {**state, "summary": summary}


def extract_key_points_node(state: AgentState) -> AgentState:
    points = llm_extract_points(state["summary"])
    return {**state, "key_points": points}


graph = StateGraph(AgentState)
graph.add_node("search", search_node)
graph.add_node("summarize", summarize_node)
graph.add_node("key_points", extract_key_points_node)

graph.set_entry_point("search")
graph.add_edge("search", "summarize")
graph.add_edge("summarize", "key_points")
graph.add_edge("key_points", END)

app = graph.compile()
