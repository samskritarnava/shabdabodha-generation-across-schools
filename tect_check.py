# -*- coding: utf-8 -*-
"""
Standalone check for the two fixes:
  1. graph_to_sb_words <-> build_cytoscape_elements round-trip (incl. the
     प्रकृ- root vs प्रनि-त्यर्थ- meaning-word case that used to get lost)
  2. that a save actually lands in sanskrit.db, not just in memory

Run with:  python3 test_roundtrip.py
Uses a throwaway sanskrit.db sitting next to database.py in this folder —
it will NOT touch any database you already have deployed elsewhere.
"""
import os
import sqlite3
from app import build_cytoscape_elements, graph_to_sb_words
import database as db

# ── 1. A sentence where one word's प्रकृ- root differs from its प्रनि-त्यर्थ-
#      meaning word (simulating a sandhi-modified root) — the case the old
#      code used to collapse into a single value and lose on save. ─────────
SAMPLE_SB_WORDS = (
    "(प्रकृ-रामस्_प्रनि-कर्तृ_वि)"
    "(प्रकृ-गच्छ_प्रनि-त्यर्थ-गम्_वि)"
)

print("=" * 70)
print("STEP 1 — parse sb_words into a graph (build_cytoscape_elements)")
print("=" * 70)
elements = build_cytoscape_elements(SAMPLE_SB_WORDS)
for el in elements:
    print(el["data"])

padartha_nodes = [el["data"] for el in elements if el["data"].get("tier") == "padartha"]
tyartha_node = next(n for n in padartha_nodes if n["role"] == "(त्यर्थ)")
assert tyartha_node.get("prakriti") == "गच्छ", (
    f"Expected the प्रकृ- root 'गच्छ' to be preserved on the node, got: {tyartha_node}"
)
print(f"\n✓ त्यर्थ node kept its प्रकृ- root separately: "
      f"label={tyartha_node['label']!r}  prakriti={tyartha_node['prakriti']!r}")

print("\n" + "=" * 70)
print("STEP 2 — rebuild sb_words from the graph (graph_to_sb_words)")
print("=" * 70)
rebuilt = graph_to_sb_words(elements)
print(rebuilt)
assert rebuilt == SAMPLE_SB_WORDS, (
    f"Round-trip mismatch!\n original: {SAMPLE_SB_WORDS}\n rebuilt:  {rebuilt}"
)
print("\n✓ Round-trip matches the original exactly (root wasn't overwritten "
      "by the meaning word).")

print("\n" + "=" * 70)
print("STEP 3 — actually write it to sanskrit.db and read it back fresh")
print("=" * 70)
db.init_db()
sentence_id = db.create_sentence("test sentence", SAMPLE_SB_WORDS)
db.bulk_insert_elements(sentence_id, elements)
print(f"Inserted sentence id={sentence_id} with {len(elements)} elements.")

# Open a brand-new connection (not reusing any in-process cache) to prove
# this really is sitting on disk in sanskrit.db and not just in a Python var.
conn = sqlite3.connect(db.DB_PATH)
conn.row_factory = sqlite3.Row
row = conn.execute("SELECT * FROM sentences WHERE id=?", (sentence_id,)).fetchone()
print(f"Row read straight from sqlite: text={row['text']!r} "
      f"raw_sb_words={row['raw_sb_words']!r}")

stored_elements = db.get_elements(sentence_id)
stored_tyartha = next(
    el["data"] for el in stored_elements
    if el["data"].get("tier") == "padartha" and el["data"].get("role") == "(त्यर्थ)"
)
print(f"त्यर्थ node as read back from the DB: {stored_tyartha}")
assert stored_tyartha.get("prakriti") == "गच्छ", "prakriti field did not survive the DB round-trip!"
print("\n✓ The prakriti field survived a real write + fresh read from sanskrit.db.")

conn.close()
print(f"\nDB file used: {db.DB_PATH}  (delete this file any time — it's a test scratch DB)")

print("\n" + "=" * 70)
print("STEP 4 — a custom relation edge (e.g. your प्रकृति edge) round-trips too")
print("=" * 70)
# Simulate: user draws a "प्रकृति" edge from the त्यर्थ node ("गम्") to the
# verb-suffix node they've labelled "ति".
sb_with_suffix = (
    "(प्रकृ-रामस्_प्रनि-कर्तृ_वि)"
    "(प्रकृ-गच्छ_प्रनि-त्यर्थ-गम्_वि)"
    "(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)"
)
els2 = build_cytoscape_elements(sb_with_suffix)
tyartha_id = next(d["id"] for d in (e["data"] for e in els2) if d.get("label") == "गम्" and d.get("role") == "(त्यर्थ)")
suffix_id = next(d["id"] for d in (e["data"] for e in els2) if d.get("label") == "ति")
els2.append({"data": {"id": "edge_user_drawn", "source": tyartha_id, "target": suffix_id,
                       "type": "maroon", "relation": "प्रकृति"}})

rebuilt2 = graph_to_sb_words(els2)
print(rebuilt2)
assert "सम्बन्ध-प्रकृति-ति" in rebuilt2, "The प्रकृति edge did not get encoded into sb_words!"
print("\n✓ The प्रकृति edge shows up in the saved sb_words text as a "
      "'_सम्बन्ध-प्रकृति-ति' segment on the गम् token.")

# And it survives a second parse -> the edge exists again after reload.
els3 = build_cytoscape_elements(rebuilt2)
edge_relations = {d.get("relation") for d in (e["data"] for e in els3) if "source" in d}
assert "प्रकृति" in edge_relations, "The प्रकृति edge did not reappear after re-parsing the saved text!"
print("✓ Re-parsing the saved text recreates the प्रकृति edge in the graph.")

print("\nALL CHECKS PASSED")