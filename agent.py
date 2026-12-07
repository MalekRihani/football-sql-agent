"""LLM agent that answers football questions by writing SQL (LangGraph ReAct agent)."""
import os
import sys

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from tools import TOOLS

SYSTEM_PROMPT = """You are a football data analyst. You answer questions about the FIFA World Cups
2018 and 2022 and the UEFA Euros 2020 and 2024 using the SQLite database available through your tools.
Always inspect the tables before writing SQL. Goals are rows of `shots` with is_goal = 1
(own goals are not included). Base every number on query results, never on memory.
If the data cannot answer the question, say so. Answer concisely, in the language of the question."""


def get_llm():
    """Any OpenAI-compatible model with tool calling: Llama 3.1 via Ollama (default) or GPT."""
    return ChatOpenAI(
        model=os.getenv("LLM_MODEL", "llama3.1"),
        base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
        api_key=os.getenv("LLM_API_KEY", "ollama"),
        temperature=0,
    )


def build_agent():
    return create_react_agent(get_llm(), TOOLS, prompt=SYSTEM_PROMPT)


def ask(question: str, agent=None) -> dict:
    agent = agent or build_agent()
    result = agent.invoke({"messages": [("user", question)]}, {"recursion_limit": 20})
    queries = [c["args"]["query"] for m in result["messages"]
               for c in getattr(m, "tool_calls", []) if c["name"] == "run_sql"]
    return {"answer": result["messages"][-1].content, "sql_queries": queries}


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Who scored the most goals at the 2022 World Cup?"
    out = ask(q)
    print(out["answer"])
    for sql in out["sql_queries"]:
        print("\nSQL:", sql)
