# Football SQL Agent 🤖⚽

An **LLM agent** that answers natural-language questions about football by **writing and running SQL** on a real database of **230 matches and 5,687 shots** from the FIFA World Cups 2018 & 2022 and UEFA Euros 2020 & 2024 ([StatsBomb Open Data](https://github.com/statsbomb/open-data)).

> *"Who scored the most goals at the 2022 World Cup?"* → the agent inspects the schema, writes the query, runs it, and answers: **Kylian Mbappé (8), ahead of Lionel Messi (7)** — and shows the SQL it used.

**Stack:** Python · LangGraph (ReAct agent) · LangChain tools · LLM with tool calling (Llama 3.1 via Ollama, or GPT) · SQLite · FastAPI

## How it works
- `build_db.py` downloads StatsBomb data and builds `football.db` with two tables: `matches` and `shots` (player, team, minute, body part, outcome, xG, location).
- `tools.py` exposes three tools to the LLM: `list_tables`, `describe_table`, `run_sql`.
- `agent.py` builds a **LangGraph ReAct agent**: the model reasons, calls tools, reads the results, fixes its SQL if there is an error, then answers.
- `app.py` serves the agent through a FastAPI endpoint `POST /ask`.

### Safety by design
- The database is opened **read-only** (`mode=ro`), and `run_sql` rejects anything that is not a `SELECT` / `WITH` query.
- Results are capped at 50 rows; the system prompt forces answers to be grounded in query results.
- Every answer is returned **with the SQL queries used**, so it can be checked.

## Run it
```bash
pip install -r requirements.txt
python build_db.py                      # builds football.db (a few minutes the first time)
ollama pull llama3.1                    # or set LLM_BASE_URL / LLM_MODEL / LLM_API_KEY for GPT
python agent.py "Which team had the highest total xG at Euro 2024?"
uvicorn app:app --reload                # then POST {"question": "..."} to /ask
```

## Example questions
- Who scored the most headed goals across all four tournaments?
- Which team created the most xG without winning the 2022 World Cup?
- How many goals were scored after the 90th minute at Euro 2020?
