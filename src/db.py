import sqlite3, json
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path("workbench.db")
EXPORT_DIR = Path("exports")

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS examples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instruction TEXT NOT NULL, context TEXT, response_a TEXT NOT NULL,
            response_b TEXT NOT NULL, domain TEXT, difficulty TEXT, created_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS annotations (
            id INTEGER PRIMARY KEY AUTOINCREMENT, example_id INTEGER NOT NULL,
            response_label TEXT NOT NULL, accuracy INTEGER, instruction_following INTEGER,
            completeness INTEGER, clarity INTEGER, notes TEXT, created_at TEXT NOT NULL,
            FOREIGN KEY(example_id) REFERENCES examples(id)
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT, example_id INTEGER NOT NULL,
            winner TEXT NOT NULL, rationale TEXT, confidence TEXT, created_at TEXT NOT NULL,
            FOREIGN KEY(example_id) REFERENCES examples(id)
        )""")

def now():
    return datetime.now(timezone.utc).isoformat()

def add_example(instruction, context, a, b, domain, difficulty):
    with connect() as con:
        cur = con.execute(
            "INSERT INTO examples(instruction,context,response_a,response_b,domain,difficulty,created_at) VALUES(?,?,?,?,?,?,?)",
            (instruction.strip(), context.strip(), a.strip(), b.strip(), domain, difficulty, now()))
        return cur.lastrowid

def list_examples():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT * FROM examples ORDER BY id DESC").fetchall()]

def save_annotation(example_id, label, scores):
    with connect() as con:
        con.execute("""INSERT INTO annotations(example_id,response_label,accuracy,instruction_following,completeness,clarity,notes,created_at)
        VALUES(?,?,?,?,?,?,?,?)""",
        (example_id,label,scores["accuracy"],scores["instruction_following"],scores["completeness"],
         scores["clarity"],scores.get("notes",""),now()))

def save_preference(example_id, winner, rationale, confidence):
    with connect() as con:
        con.execute("INSERT INTO preferences(example_id,winner,rationale,confidence,created_at) VALUES(?,?,?,?,?)",
                    (example_id,winner,rationale,confidence,now()))

def stats():
    with connect() as con:
        return {
            "examples": con.execute("SELECT COUNT(*) FROM examples").fetchone()[0],
            "annotations": con.execute("SELECT COUNT(*) FROM annotations").fetchone()[0],
            "preferences": con.execute("SELECT COUNT(*) FROM preferences").fetchone()[0],
        }

def export_jsonl():
    EXPORT_DIR.mkdir(exist_ok=True)
    with connect() as con:
        examples = [dict(r) for r in con.execute("SELECT * FROM examples").fetchall()]
        prefs = [dict(r) for r in con.execute("SELECT * FROM preferences WHERE winner IN ('A','B')").fetchall()]
    by_id = {e["id"]: e for e in examples}
    sft_path = EXPORT_DIR / "sft_train.jsonl"
    dpo_path = EXPORT_DIR / "dpo_preferences.jsonl"
    with sft_path.open("w", encoding="utf-8") as f:
        for p in prefs:
            e = by_id[p["example_id"]]
            chosen = e["response_a"] if p["winner"] == "A" else e["response_b"]
            f.write(json.dumps({"prompt": e["instruction"], "completion": chosen, "domain": e["domain"]}, ensure_ascii=False) + "\n")
    with dpo_path.open("w", encoding="utf-8") as f:
        for p in prefs:
            e = by_id[p["example_id"]]
            chosen = e["response_a"] if p["winner"] == "A" else e["response_b"]
            rejected = e["response_b"] if p["winner"] == "A" else e["response_a"]
            f.write(json.dumps({"prompt": e["instruction"], "chosen": chosen, "rejected": rejected}, ensure_ascii=False) + "\n")
    return {"SFT dataset": str(sft_path), "DPO preference dataset": str(dpo_path)}
