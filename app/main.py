from fastapi import FastAPI
from pydantic import BaseModel
from agent import agent
from llm import explain

app = FastAPI()

class Query(BaseModel):
    question: str

@app.post("/ask")
def ask(query: Query):
    state = agent.invoke({"question": query.question})
    if state.get("error"):
        return {"error": state["error"]}
    return {
        "sql": state["sql"],
        "result": state["result"],
        "answer": explain(query.question, state["result"]),
    }