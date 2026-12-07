"""Build a SQLite database of international tournaments from StatsBomb Open Data."""
import json
import sqlite3
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
CACHE = Path(__file__).resolve().parent / "data_cache"
DB_PATH = Path(__file__).resolve().parent / "football.db"
COMPETITIONS = [(43, 106), (43, 3), (55, 282), (55, 43)]  # World Cups 2022/2018, Euros 2024/2020

SCHEMA = """
CREATE TABLE matches (
    match_id INTEGER PRIMARY KEY, competition TEXT, season TEXT, match_date TEXT, stage TEXT,
    home_team TEXT, away_team TEXT, home_score INTEGER, away_score INTEGER, stadium TEXT
);
CREATE TABLE shots (
    shot_id TEXT PRIMARY KEY, match_id INTEGER REFERENCES matches(match_id), team TEXT, player TEXT,
    minute INTEGER, period INTEGER, shot_type TEXT, body_part TEXT, outcome TEXT,
    is_goal INTEGER, xg REAL, x REAL, y REAL
);
"""


def fetch(path: str):
    local = CACHE / path
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(f"{BASE}/{path}") as r:
            local.write_bytes(r.read())
    return json.loads(local.read_text(encoding="utf-8"))


def main():
    DB_PATH.unlink(missing_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.executescript(SCHEMA)
    for cid, sid in COMPETITIONS:
        for m in fetch(f"matches/{cid}/{sid}.json"):
            con.execute("INSERT INTO matches VALUES (?,?,?,?,?,?,?,?,?,?)", (
                m["match_id"], m["competition"]["competition_name"], m["season"]["season_name"],
                m["match_date"], m["competition_stage"]["name"], m["home_team"]["home_team_name"],
                m["away_team"]["away_team_name"], m["home_score"], m["away_score"],
                (m.get("stadium") or {}).get("name")))
            for ev in fetch(f"events/{m['match_id']}.json"):
                if ev["type"]["name"] != "Shot" or ev["period"] == 5:  # skip penalty shoot-outs
                    continue
                s = ev["shot"]
                con.execute("INSERT INTO shots VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                    ev["id"], m["match_id"], ev["team"]["name"], ev["player"]["name"], ev["minute"],
                    ev["period"], s["type"]["name"], s["body_part"]["name"], s["outcome"]["name"],
                    int(s["outcome"]["name"] == "Goal"), s.get("statsbomb_xg"), *ev["location"][:2]))
        print(f"competition {cid}/{sid} loaded")
    con.commit()
    n_m, n_s = (con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("matches", "shots"))
    print(f"{DB_PATH.name}: {n_m} matches, {n_s} shots")


if __name__ == "__main__":
    main()
