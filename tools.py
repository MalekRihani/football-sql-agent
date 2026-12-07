"""Read-only SQL tools exposed to the agent."""
import sqlite3
from pathlib import Path

from langchain_core.tools import tool

DB_PATH = Path(__file__).resolve().parent / "football.db"
MAX_ROWS = 50


def _connect():
    # read-only connection: the agent can never modify the database
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


@tool
def list_tables() -> str:
    """List the tables available in the football database."""
    with _connect() as con:
        rows = con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    return ", ".join(r[0] for r in rows)


@tool
def describe_table(table: str) -> str:
    """Return the columns of a table and three example rows."""
    with _connect() as con:
        cols = con.execute(f"PRAGMA table_info({table})").fetchall()
        if not cols:
            return f"Unknown table '{table}'."
        sample = con.execute(f"SELECT * FROM {table} LIMIT 3").fetchall()
    header = ", ".join(f"{c[1]} {c[2]}" for c in cols)
    return f"Columns: {header}\nExamples: {sample}"


@tool
def run_sql(query: str) -> str:
    """Run a read-only SQLite SELECT query and return at most 50 rows."""
    if not query.strip().lower().startswith(("select", "with")):
        return "Error: only SELECT queries are allowed."
    try:
        with _connect() as con:
            cur = con.execute(query)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchmany(MAX_ROWS)
    except sqlite3.Error as e:
        return f"SQL error: {e}. Fix the query and try again."
    return f"Columns: {cols}\nRows: {rows}"


TOOLS = [list_tables, describe_table, run_sql]
