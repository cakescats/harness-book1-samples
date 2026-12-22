for agent in [
    LangGraphAGUIAgent(name="research_agent", description="Исследование и поиск фактов", graph=research_graph),
    LangGraphAGUIAgent(name="travel_agent", description="Планирование поездок", graph=travel_graph),
    LangGraphAGUIAgent(name="router_agent", description="Определяет, какой агент нужен", graph=router_graph),
]:
    add_langgraph_fastapi_endpoint(app=app, agent=agent, path=f"/copilotkit/{agent.name}")
