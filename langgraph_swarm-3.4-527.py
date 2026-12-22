# pip install langgraph langchain-anthropic
import operator
from typing import Annotated, TypedDict
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel

llm = ChatAnthropic(model="claude-sonnet-5-5")


class Plan(BaseModel):
    subtasks: list[str]


class State(TypedDict):
    goal: str
    subtasks: list[str]
    # редьюсер: результаты исполнителей складываются, а не затирают друг друга
    results: Annotated[list[tuple[int, str]], operator.add]
    report: str


class WorkerState(TypedDict):
    index: int
    brief: str


def planner(state: State):
    structured = llm.with_structured_output(Plan, method="json_schema")
    plan = structured.invoke(
        f"Разбей на независимые подзадачи (не больше 8): {state['goal']}"
    )
    return {"subtasks": plan.subtasks[:8]}


def fan_out(state: State):
    return [Send("worker", {"index": i, "brief": text})
            for i, text in enumerate(state["subtasks"])]


def worker(state: WorkerState):
    answer = llm.invoke(state["brief"])
    return {"results": [(state["index"], answer.text)]}


def synthesizer(state: State):
    # порядок параллельных ответов не гарантирован, поэтому сортируем
    parts = [text for _, text in sorted(state["results"])]
    answer = llm.invoke("Собери отчет:\n\n" + "\n\n".join(parts))
    return {"report": answer.text}


builder = StateGraph(State)
builder.add_node("planner", planner)
builder.add_node("worker", worker)
builder.add_node("synthesizer", synthesizer)
builder.add_edge(START, "planner")
builder.add_conditional_edges("planner", fan_out, ["worker"])
builder.add_edge("worker", "synthesizer")
builder.add_edge("synthesizer", END)
graph = builder.compile()
result = graph.invoke(
    {"goal": "Сравни три подхода к памяти агентов"},
    {"max_concurrency": 4},  # на верхнем уровне, не внутри "configurable"
)


print(result["report"])
