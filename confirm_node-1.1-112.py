from langgraph.types import interrupt


def confirm_before_send_node(state: AgentState) -> AgentState:
    decision = interrupt({
        "question": "Отправить письмо клиенту с этим текстом?",
        "draft": state["summary"],
    })
    if decision != "approve":
        return {**state, "summary": "Отменено пользователем"}
    return state


graph.add_node("confirm", confirm_before_send_node)
graph.add_edge("key_points", "confirm")
app = graph.compile()          # agent.py:app из langgraph.json
