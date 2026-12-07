"""FastAPI service exposing the football SQL agent."""
from functools import lru_cache

from fastapi import FastAPI
from pydantic import BaseModel

from agent import ask, build_agent

app = FastAPI(title="Football SQL Agent")


class Question(BaseModel):
    question: str


@lru_cache
def agent():
    return build_agent()


@app.post("/ask")
def ask_endpoint(q: Question):
    return ask(q.question, agent())
