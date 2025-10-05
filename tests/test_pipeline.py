import os
from src.main import ingest_file
from src.memory_store import query_memories

def test_end_to_end(tmp_path):
    p = tmp_path / "mini_story.txt"
    p.write_text("Alice and Bob explore a castle where a dragon once slept. The detective searches for clues about a missing crown.")
    ingest_file(str(p))
    res = query_memories("Who searched for clues?")
    assert res.get("ids") and res["ids"][0], "Expected at least one result"