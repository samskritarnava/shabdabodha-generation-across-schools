"""
database.py — SQLite persistence for the Sanskrit Padārtha Curation Workbench.

Storage model mirrors Cytoscape.js element JSON directly, so graph state can be
saved/restored with zero translation:

  sentences(id, text, raw_sb_words, model_raw_sb_words, model_name,
            model_generated_at, verified, created_at)
      - raw_sb_words        : CURRENT authoritative sb_words, re-derived from
                               the graph after every expert edit. This is the
                               "corrected" side of the pair.
      - model_raw_sb_words  : the Gemini output exactly as generated, captured
                               ONCE at creation time and never overwritten
                               afterward. This is the "before correction" side
                               of the pair. NULL if the sentence was entered
                               by hand rather than generated.
      - model_name          : which model/config produced model_raw_sb_words
                               (for comparing across model versions later).
      - model_generated_at  : when model_raw_sb_words was captured.
  elements(id, sentence_id, kind, data, position)
      - id        : the Cytoscape element id (e.g. "node_3", "rel_k_node_5")
      - kind      : 'node' or 'edge'
      - data      : JSON blob of the Cytoscape `data` object
      - position  : JSON blob {x,y}, only present for nodes

Every expert edit (label change, relation retype, drag reposition, edge relink,
new node/edge drawn by hand) is written straight to this table, so nothing an
expert corrects on the graph is ever lost on refresh — and because
model_raw_sb_words is never touched by any of that, the original model output
survives every single one of those edits too, so (model_raw_sb_words,
raw_sb_words) always gives you a clean (before, after) correction pair.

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
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    text                TEXT NOT NULL,
    raw_sb_words        TEXT,
    model_raw_sb_words  TEXT,
    model_name          TEXT,
    model_generated_at  TIMESTAMP,
    verified            INTEGER DEFAULT 0,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
    "sentences": {
        "id", "text", "raw_sb_words", "model_raw_sb_words", "model_name",
        "model_generated_at", "verified", "created_at",
    },
    "elements": {"id", "sentence_id", "kind", "data", "position"},
}

# Columns that are safe to add to an existing table with a plain
# ALTER TABLE ... ADD COLUMN (nullable, no backfill needed) rather than
# treating the whole database as incompatible and wiping it. Keep this in
# sync with any new nullable columns added to REQUIRED_COLUMNS above.
ADDITIVE_COLUMNS = {
    "sentences": {
        "model_raw_sb_words": "TEXT",
        "model_name": "TEXT",
        "model_generated_at": "TIMESTAMP",
    },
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


def _missing_columns(conn, tables):
    """Returns {table: {missing_col, ...}} for every required column not
    currently present on an existing table. A table absent entirely is
    skipped here (CREATE TABLE IF NOT EXISTS handles that case)."""
    missing = {}
    for table, cols in REQUIRED_COLUMNS.items():
        if table not in tables:
            continue
        gap = cols - _existing_columns(conn, table)
        if gap:
            missing[table] = gap
    return missing


def _try_additive_migration(conn, missing):
    """Attempts to close every gap in `missing` with a plain ALTER TABLE
    ADD COLUMN. Returns True only if every missing column across every
    table was one we know how to add this way (i.e. no data was at risk)."""
    for table, cols in missing.items():
        safe_cols = ADDITIVE_COLUMNS.get(table, {})
        if not cols.issubset(safe_cols.keys()):
            return False  # at least one column we don't have a safe migration for
    for table, cols in missing.items():
        safe_cols = ADDITIVE_COLUMNS[table]
        for col in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {safe_cols[col]}")
    conn.commit()
    return True


def init_db():
    """Create the schema if missing.

    If sanskrit.db already exists:
      - If it's only missing columns we know are safe to add (see
        ADDITIVE_COLUMNS — nullable, no backfill needed, e.g. the
        model_raw_sb_words/model_name/model_generated_at columns), migrate it
        in place with ALTER TABLE ADD COLUMN so existing sentences/elements on
        a shared server are never lost.
      - Only if it's incompatible in some other way (column we don't know how
        to add safely) is it renamed to a timestamped backup and a fresh
        database created in its place, rather than crashing on every request
        with 'table X has no column named Y'.
    """
    if os.path.exists(DB_PATH):
        conn = get_conn()
        tables = {row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()}
        missing = _missing_columns(conn, tables)
        if missing:
            migrated = _try_additive_migration(conn, missing)
            if migrated:
                print(f"[db] Migrated sanskrit.db in place: added columns {missing}.")
            else:
                conn.close()
                backup_path = f"{DB_PATH}.incompatible-{int(time.time())}.bak"
                os.rename(DB_PATH, backup_path)
                print(f"[db] Existing sanskrit.db had an incompatible schema; "
                      f"backed it up to {backup_path} and created a fresh database.")
                conn = get_conn()
        conn.close()

    conn = get_conn()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


# ── Sentences ────────────────────────────────────────────────────────────
def create_sentence(text, raw_sb_words, model_raw_sb_words=None, model_name=None):
    """`raw_sb_words` is the current/corrected sb_words being saved (whatever
    was in the textarea when the expert hit "Parse & Save" — it may already
    include hand edits). `model_raw_sb_words`, if provided, is the Gemini
    output exactly as generated, captured once here and never written to
    again — it's the fixed "before correction" reference point for this
    sentence for as long as the sentence exists."""
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO sentences (text, raw_sb_words, model_raw_sb_words, model_name, "
        "model_generated_at) VALUES (?,?,?,?, CASE WHEN ? IS NOT NULL THEN CURRENT_TIMESTAMP END)",
        (
            text,
            raw_sb_words,
            model_raw_sb_words,
            model_name if model_raw_sb_words else None,
            model_raw_sb_words,
        ),
    )
    sentence_id = cur.lastrowid
    conn.commit()
    conn.close()
    return sentence_id


def list_sentences():
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, text, verified, created_at, "
        "(model_raw_sb_words IS NOT NULL) AS has_model_output "
        "FROM sentences ORDER BY id DESC"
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


def update_raw_sb_words(sentence_id, raw_sb_words):
    conn = get_conn()
    conn.execute(
        "UPDATE sentences SET raw_sb_words=? WHERE id=?",
        (raw_sb_words, sentence_id),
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
    """Returns elements in a stable, deterministic order (SQLite rowid, i.e.
    insertion order) rather than leaving it unspecified. This matters beyond
    just tidiness: graph_to_sb_words() orders tokens primarily by canvas
    x-position but falls back to input-list order for exact ties (e.g. two
    nodes created at the same instant), so an unordered SELECT could
    silently reshuffle a sentence's token order between saves."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM elements WHERE sentence_id=? ORDER BY rowid", (sentence_id,)
    ).fetchall()
    conn.close()
    out = []
    for r in rows:
        el = {"data": json.loads(r["data"])}
        if r["position"]:
            el["position"] = json.loads(r["position"])
        out.append(el)
    return out


def token_segment_conflict(sentence_id, source, target, exclude_edge_id=None):
    """Checks whether adding/patching a `segment` edge between `source` and
    `target` would give some padartha token a *second* segment edge into a
    pada (word) node. A token is only ever supposed to belong to one word;
    a second segment edge would silently duplicate that token into two
    words when graph_to_sb_words() rebuilds the sb_words text, with no
    error and no visual sign on the canvas. Returns the conflicting token's
    node id, or None if there's no conflict.

    `exclude_edge_id` lets a patch to an *existing* segment edge (e.g.
    relinking it) check against every OTHER edge without tripping over
    itself.
    """
    elements = get_elements(sentence_id)
    nodes = {el["data"]["id"]: el["data"] for el in elements if "source" not in el["data"]}
    src_node, tgt_node = nodes.get(source), nodes.get(target)
    if not src_node or not tgt_node:
        return None

    if src_node.get("tier") == "pada" and tgt_node.get("tier") != "pada":
        token_id = target
    elif tgt_node.get("tier") == "pada" and src_node.get("tier") != "pada":
        token_id = source
    else:
        return None  # not a pada<->token edge at all (e.g. both padas, or neither)

    for el in elements:
        d = el["data"]
        if "source" not in d or d.get("relation") != "segment":
            continue
        if exclude_edge_id and d["id"] == exclude_edge_id:
            continue
        if token_id in (d.get("source"), d.get("target")):
            return token_id
    return None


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


# ── Correction pairs (for dataset export) ───────────────────────────────
def list_correction_pairs(verified_only=True):
    """Returns every sentence that has a captured model output, as
    (model_raw_sb_words, raw_sb_words) pairs — i.e. the (before, after)
    correction data. By default only verified sentences are included, since
    an expert marking "Verified" is the signal that raw_sb_words is actually
    trustworthy as ground truth; set verified_only=False to include
    in-progress corrections too."""
    conn = get_conn()
    query = (
        "SELECT id, text, model_raw_sb_words, raw_sb_words, model_name, "
        "model_generated_at, verified, created_at FROM sentences "
        "WHERE model_raw_sb_words IS NOT NULL"
    )
    if verified_only:
        query += " AND verified = 1"
    query += " ORDER BY id"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]


if __name__ == "__main__":
    init_db()
    print(f"Database ready at {DB_PATH}")