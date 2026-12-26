from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from llm import generate_sql
from guardrails import is_safe
from db import run_query

class State(TypedDict, total=False):
    question: str
    sql: str
    tries: int
    result: list
    error: str

def write_sql(state):
    question = state["question"]
    if state.get("sql"):
        question += f"\nThis SQL was rejected: {state['sql']}. Fix it."
    return {"sql": generate_sql(question), "tries": state.get("tries", 0) + 1}

def check(state):
    if is_safe(state["sql"]):
        return "run"
    return "retry" if state["tries"] <= 2 else "stop"

def run(state):
    return {"result": run_query(state["sql"])}

def stop(state):
    return {"error": "Could not create a safe query."}

graph = StateGraph(State)
graph.add_node("write_sql", write_sql)
graph.add_node("run", run)
graph.add_node("stop", stop)
graph.add_edge(START, "write_sql")
graph.add_conditional_edges("write_sql", check, {"run": "run", "retry": "write_sql", "stop": "stop"})
graph.add_edge("run", END)
graph.add_edge("stop", END)
agent = graph.compile()

if __name__ == "__main__":
    print(agent.invoke({"question": "What is the total sales for Electronics?"}))