# """
# db.py — SQLite persistence for the Sanskrit Padārtha Curation Workbench.

# Storage model mirrors Cytoscape.js element JSON directly, so graph state can be
# saved/restored with zero translation:

#   sentences(id, text, raw_sb_words, verified, created_at)
#   elements(id, sentence_id, kind, data, position)
#       - id        : the Cytoscape element id (e.g. "node_3", "rel_k_node_5")
#       - kind      : 'node' or 'edge'
#       - data      : JSON blob of the Cytoscape `data` object
#       - position  : JSON blob {x,y}, only present for nodes

# Every expert edit (label change, relation retype, drag reposition, edge relink,
# new relation drawn by hand) is written straight to this table, so nothing an
# expert corrects on the graph is ever lost on refresh.

# Run `python db.py` once to create sanskrit.db next to this file.
# """
# import sqlite3
# import os
# import json

# DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sanskrit.db")

# SCHEMA = """
# PRAGMA foreign_keys = ON;

# CREATE TABLE IF NOT EXISTS sentences (
#     id              INTEGER PRIMARY KEY AUTOINCREMENT,
#     text            TEXT NOT NULL,
#     raw_sb_words    TEXT,
#     verified        INTEGER DEFAULT 0,
#     created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# );

# CREATE TABLE IF NOT EXISTS elements (
#     id              TEXT NOT NULL,
#     sentence_id     INTEGER NOT NULL REFERENCES sentences(id) ON DELETE CASCADE,
#     kind            TEXT NOT NULL CHECK(kind IN ('node','edge')),
#     data            TEXT NOT NULL,
#     position        TEXT,
#     PRIMARY KEY (id, sentence_id)
# );

# CREATE INDEX IF NOT EXISTS idx_elements_sentence ON elements(sentence_id);
# """


# REQUIRED_COLUMNS = {
#     "sentences": {"id", "text", "raw_sb_words", "verified", "created_at"},
#     "elements": {"id", "sentence_id", "kind", "data", "position"},
# }


# def get_conn():
#     conn = sqlite3.connect(DB_PATH)
#     conn.row_factory = sqlite3.Row
#     conn.execute("PRAGMA foreign_keys = ON")
#     return conn


# def _existing_columns(conn, table):
#     try:
#         return {row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
#     except sqlite3.Error:
#         return set()


# def _schema_is_compatible(conn):
#     """True only if every table we rely on already has every column we read/write."""
#     tables = {row[0] for row in conn.execute(
#         "SELECT name FROM sqlite_master WHERE type='table'"
#     ).fetchall()}
#     for table, cols in REQUIRED_COLUMNS.items():
#         if table not in tables:
#             continue  # missing table is fine, CREATE TABLE IF NOT EXISTS will add it
#         if not cols.issubset(_existing_columns(conn, table)):
#             return False
#     return True


# def init_db():
#     """Create the schema if missing. If sanskrit.db already exists from an older,
#     incompatible version of this app (different/missing columns), it is renamed
#     to a timestamped backup and a fresh database is created in its place, rather
#     than crashing on every request with 'table X has no column named Y'."""
#     if os.path.exists(DB_PATH):
#         conn = get_conn()
#         compatible = _schema_is_compatible(conn)
#         conn.close()
#         if not compatible:
#             import time
#             backup_path = f"{DB_PATH}.incompatible-{int(time.time())}.bak"
#             os.rename(DB_PATH, backup_path)
#             print(f"[db] Existing sanskrit.db had an incompatible schema; "
#                   f"backed it up to {backup_path} and created a fresh database.")

#     conn = get_conn()
#     conn.executescript(SCHEMA)
#     conn.commit()
#     conn.close()


# # ── Sentences ────────────────────────────────────────────────────────────
# def create_sentence(text, raw_sb_words):
#     conn = get_conn()
#     cur = conn.execute(
#         "INSERT INTO sentences (text, raw_sb_words) VALUES (?,?)",
#         (text, raw_sb_words),
#     )
#     sentence_id = cur.lastrowid
#     conn.commit()
#     conn.close()
#     return sentence_id


# def list_sentences():
#     conn = get_conn()
#     rows = conn.execute(
#         "SELECT id, text, verified, created_at FROM sentences ORDER BY id DESC"
#     ).fetchall()
#     conn.close()
#     return [dict(r) for r in rows]


# def get_sentence(sentence_id):
#     conn = get_conn()
#     row = conn.execute("SELECT * FROM sentences WHERE id=?", (sentence_id,)).fetchone()
#     conn.close()
#     return dict(row) if row else None


# def delete_sentence(sentence_id):
#     conn = get_conn()
#     conn.execute("DELETE FROM sentences WHERE id=?", (sentence_id,))
#     conn.commit()
#     conn.close()


# def set_verified(sentence_id, verified):
#     conn = get_conn()
#     conn.execute(
#         "UPDATE sentences SET verified=? WHERE id=?",
#         (1 if verified else 0, sentence_id),
#     )
#     conn.commit()
#     conn.close()


# # ── Elements (nodes & edges) ────────────────────────────────────────────
# def _kind_of(data):
#     return "edge" if ("source" in data and "target" in data) else "node"


# def bulk_insert_elements(sentence_id, elements):
#     """Insert/replace many Cytoscape elements at once (used on initial parse)."""
#     conn = get_conn()
#     for el in elements:
#         d = el["data"]
#         conn.execute(
#             "INSERT OR REPLACE INTO elements (id, sentence_id, kind, data, position) "
#             "VALUES (?,?,?,?,?)",
#             (
#                 d["id"],
#                 sentence_id,
#                 _kind_of(d),
#                 json.dumps(d, ensure_ascii=False),
#                 json.dumps(el["position"]) if el.get("position") else None,
#             ),
#         )
#     conn.commit()
#     conn.close()


# def upsert_element(sentence_id, element):
#     bulk_insert_elements(sentence_id, [element])


# def get_elements(sentence_id):
#     conn = get_conn()
#     rows = conn.execute(
#         "SELECT * FROM elements WHERE sentence_id=?", (sentence_id,)
#     ).fetchall()
#     conn.close()
#     out = []
#     for r in rows:
#         el = {"data": json.loads(r["data"])}
#         if r["position"]:
#             el["position"] = json.loads(r["position"])
#         out.append(el)
#     return out


# def patch_element_data(sentence_id, element_id, patch):
#     """Shallow-merge `patch` into the stored `data` object (label/role/relation/target/...)."""
#     conn = get_conn()
#     row = conn.execute(
#         "SELECT data FROM elements WHERE id=? AND sentence_id=?",
#         (element_id, sentence_id),
#     ).fetchone()
#     if row is None:
#         conn.close()
#         return False
#     d = json.loads(row["data"])
#     d.update(patch)
#     conn.execute(
#         "UPDATE elements SET data=?, kind=? WHERE id=? AND sentence_id=?",
#         (json.dumps(d, ensure_ascii=False), _kind_of(d), element_id, sentence_id),
#     )
#     conn.commit()
#     conn.close()
#     return True


# def patch_element_position(sentence_id, element_id, position):
#     conn = get_conn()
#     conn.execute(
#         "UPDATE elements SET position=? WHERE id=? AND sentence_id=?",
#         (json.dumps(position), element_id, sentence_id),
#     )
#     conn.commit()
#     conn.close()


# def delete_element(sentence_id, element_id):
#     conn = get_conn()
#     conn.execute(
#         "DELETE FROM elements WHERE id=? AND sentence_id=?", (element_id, sentence_id)
#     )
#     conn.commit()
#     conn.close()


# if __name__ == "__main__":
#     init_db()
#     print(f"Database ready at {DB_PATH}")


"""
database.py — SQLite persistence for the Sanskrit Padārtha Curation Workbench.

Storage model mirrors Cytoscape.js element JSON directly, so graph state can be
saved/restored with zero translation:

  sentences(id, text, raw_sb_words, verified, created_at)
  elements(id, sentence_id, kind, data, position)
      - id        : the Cytoscape element id (e.g. "node_3", "rel_k_node_5")
      - kind      : 'node' or 'edge'
      - data      : JSON blob of the Cytoscape `data` object
      - position  : JSON blob {x,y}, only present for nodes

Every expert edit (label change, relation retype, drag reposition, edge relink,
new node/edge drawn by hand) is written straight to this table, so nothing an
expert corrects on the graph is ever lost on refresh.

Run `python database.py` once to create sanskrit.db next to this file (it is
also created automatically the first time app.py imports this module).
"""
import sqlite3
import os
import json
import time

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sanskrit.db")

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sentences (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    text            TEXT NOT NULL,
    raw_sb_words    TEXT,
    verified        INTEGER DEFAULT 0,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS elements (
    id              TEXT NOT NULL,
    sentence_id     INTEGER NOT NULL REFERENCES sentences(id) ON DELETE CASCADE,
    kind            TEXT NOT NULL CHECK(kind IN ('node','edge')),
    data            TEXT NOT NULL,
    position        TEXT,
    PRIMARY KEY (id, sentence_id)
);

CREATE INDEX IF NOT EXISTS idx_elements_sentence ON elements(sentence_id);
"""

REQUIRED_COLUMNS = {
    "sentences": {"id", "text", "raw_sb_words", "verified", "created_at"},
    "elements": {"id", "sentence_id", "kind", "data", "position"},
}


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _existing_columns(conn, table):
    try:
        return {row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    except sqlite3.Error:
        return set()


def _schema_is_compatible(conn):
    """True only if every table we rely on already has every column we read/write."""
    tables = {row[0] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()}
    for table, cols in REQUIRED_COLUMNS.items():
        if table not in tables:
            continue  # missing table is fine, CREATE TABLE IF NOT EXISTS will add it
        if not cols.issubset(_existing_columns(conn, table)):
            return False
    return True


def init_db():
    """Create the schema if missing. If sanskrit.db already exists from an older,
    incompatible version of this app (different/missing columns), it is renamed
    to a timestamped backup and a fresh database is created in its place, rather
    than crashing on every request with 'table X has no column named Y'."""
    if os.path.exists(DB_PATH):
        conn = get_conn()
        compatible = _schema_is_compatible(conn)
        conn.close()
        if not compatible:
            backup_path = f"{DB_PATH}.incompatible-{int(time.time())}.bak"
            os.rename(DB_PATH, backup_path)
            print(f"[db] Existing sanskrit.db had an incompatible schema; "
                  f"backed it up to {backup_path} and created a fresh database.")

    conn = get_conn()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


# ── Sentences ────────────────────────────────────────────────────────────
def create_sentence(text, raw_sb_words):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO sentences (text, raw_sb_words) VALUES (?,?)",
        (text, raw_sb_words),
    )
    sentence_id = cur.lastrowid
    conn.commit()
    conn.close()
    return sentence_id


def list_sentences():
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, text, verified, created_at FROM sentences ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_sentence(sentence_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM sentences WHERE id=?", (sentence_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def delete_sentence(sentence_id):
    """Deletes the sentence; its elements go with it via ON DELETE CASCADE
    (foreign_keys is turned on for this connection)."""
    conn = get_conn()
    conn.execute("DELETE FROM sentences WHERE id=?", (sentence_id,))
    conn.commit()
    conn.close()


def set_verified(sentence_id, verified):
    conn = get_conn()
    conn.execute(
        "UPDATE sentences SET verified=? WHERE id=?",
        (1 if verified else 0, sentence_id),
    )
    conn.commit()
    conn.close()


# ── Elements (nodes & edges) ────────────────────────────────────────────
def _kind_of(data):
    return "edge" if ("source" in data and "target" in data) else "node"


def bulk_insert_elements(sentence_id, elements):
    """Insert/replace many Cytoscape elements at once (used on initial parse)."""
    conn = get_conn()
    for el in elements:
        d = el["data"]
        conn.execute(
            "INSERT OR REPLACE INTO elements (id, sentence_id, kind, data, position) "
            "VALUES (?,?,?,?,?)",
            (
                d["id"],
                sentence_id,
                _kind_of(d),
                json.dumps(d, ensure_ascii=False),
                json.dumps(el["position"]) if el.get("position") else None,
            ),
        )
    conn.commit()
    conn.close()


def upsert_element(sentence_id, element):
    bulk_insert_elements(sentence_id, [element])


def get_elements(sentence_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM elements WHERE sentence_id=?", (sentence_id,)
    ).fetchall()
    conn.close()
    out = []
    for r in rows:
        el = {"data": json.loads(r["data"])}
        if r["position"]:
            el["position"] = json.loads(r["position"])
        out.append(el)
    return out


def patch_element_data(sentence_id, element_id, patch):
    """Shallow-merge `patch` into the stored `data` object (label/role/relation/target/...)."""
    conn = get_conn()
    row = conn.execute(
        "SELECT data FROM elements WHERE id=? AND sentence_id=?",
        (element_id, sentence_id),
    ).fetchone()
    if row is None:
        conn.close()
        return False
    d = json.loads(row["data"])
    d.update(patch)
    conn.execute(
        "UPDATE elements SET data=?, kind=? WHERE id=? AND sentence_id=?",
        (json.dumps(d, ensure_ascii=False), _kind_of(d), element_id, sentence_id),
    )
    conn.commit()
    conn.close()
    return True


def patch_element_position(sentence_id, element_id, position):
    conn = get_conn()
    conn.execute(
        "UPDATE elements SET position=? WHERE id=? AND sentence_id=?",
        (json.dumps(position), element_id, sentence_id),
    )
    conn.commit()
    conn.close()


def delete_element(sentence_id, element_id):
    """Deletes a single element row (used internally by delete_element_cascade;
    call that instead when deleting a node, so dangling edges aren't left behind)."""
    conn = get_conn()
    conn.execute(
        "DELETE FROM elements WHERE id=? AND sentence_id=?", (element_id, sentence_id)
    )
    conn.commit()
    conn.close()


def delete_element_cascade(sentence_id, element_id):
    """Deletes an element. If it's a node, also deletes every edge whose
    source or target is that node — otherwise a stale edge referencing a
    missing node would crash Cytoscape.js on the next graph load.
    Returns the list of element ids actually removed (node + any edges)."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, kind, data FROM elements WHERE sentence_id=?", (sentence_id,)
    ).fetchall()

    target_row = next((r for r in rows if r["id"] == element_id), None)
    if target_row is None:
        conn.close()
        return []

    removed_ids = [element_id]
    if target_row["kind"] == "node":
        for r in rows:
            if r["kind"] != "edge":
                continue
            d = json.loads(r["data"])
            if d.get("source") == element_id or d.get("target") == element_id:
                removed_ids.append(r["id"])

    conn.executemany(
        "DELETE FROM elements WHERE id=? AND sentence_id=?",
        [(rid, sentence_id) for rid in removed_ids],
    )
    conn.commit()
    conn.close()
    return removed_ids


if __name__ == "__main__":
    init_db()
    print(f"Database ready at {DB_PATH}")