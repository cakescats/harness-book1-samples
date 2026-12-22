# main.py
from fastapi import FastAPI
from copilotkit import LangGraphAGUIAgent
from ag_ui_langgraph import add_langgraph_fastapi_endpoint
from langgraph.checkpoint.memory import MemorySaver
from agent import graph            # StateGraph из листинга выше (agent.py)

app = FastAPI()

add_langgraph_fastapi_endpoint(
    app=app,
    agent=LangGraphAGUIAgent(
        name="research_agent",
        description="Ищет и суммирует информацию",
        graph=graph.compile(checkpointer=MemorySaver()),
    ),
    path="/copilotkit",
)
