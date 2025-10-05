import argparse
import os
from .utils import simple_title_from_text, extract_characters, extract_events_and_themes, summarize
from .memory_store import upsert_story, query_memories, bump_access_count

def ingest_file(path: str):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read().strip()
    title = simple_title_from_text(text)
    chars = extract_characters(text)
    events, themes = extract_events_and_themes(text)
    summary = summarize(text, max_chars=500)
    mem = upsert_story(title=title, content_summary=summary, characters=chars, key_events=events, themes=themes)
    print(f"[INGESTED] {os.path.basename(path)} -> title='{mem.title}' characters={mem.characters} events={mem.key_events} themes={mem.themes}")

def ingest_folder(folder: str):
    for fname in os.listdir(folder):
        if fname.lower().endswith(".txt"):
            ingest_file(os.path.join(folder, fname))

def interactive_chat():
    print("=== Story Recall Bot===")
    print("Type your query. Type 'exit' to quit.")
    while True:
        q = input("\nYou: ").strip()
        if q.lower() in {"exit","quit"}:
            break
        res = query_memories(q, top_k=3)
        ids = res.get("ids", [[]])[0]
        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        if not ids:
            print("Bot: I couldn't find anything relevant yet. Try ingesting more stories.")
            continue
        print("\n[Top Matches]")
        for i, mid in enumerate(ids):
            title = metas[i].get("title","(no-title)")
            score = 1 - res.get("distances", [[1]])[0][i] if res.get("distances") else 0.0
            print(f"{i+1}. {title}  (similarity ≈ {score:.3f})\n   Summary: {docs[i][:180]}{'…' if len(docs[i])>180 else ''}")
        bump_access_count(ids)

def main():
    parser = argparse.ArgumentParser(description="Story Recall Bot - 40% milestone")
    parser.add_argument("--ingest", type=str, help="Path to folder with .txt stories to ingest", default=None)
    parser.add_argument("--query", type=str, help="Single query to run after ingestion", default=None)
    parser.add_argument("--chat", action="store_true", help="Run interactive chat mode after ingestion")
    args = parser.parse_args()

    if args.ingest and os.path.isdir(args.ingest):
        ingest_folder(args.ingest)
    elif args.ingest and os.path.isfile(args.ingest):
        ingest_file(args.ingest)

    if args.query:
        res = query_memories(args.query, top_k=3)
        ids = res.get("ids", [[]])[0]
        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        if not ids:
            print("No results. Ingest some stories first.")
        else:
            print("\n[Results]")
            for i, mid in enumerate(ids):
                title = metas[i].get("title","(no-title)")
                score = 1 - res.get("distances", [[1]])[0][i] if res.get("distances") else 0.0
                print(f"{i+1}. {title}  (similarity ≈ {score:.3f})\n   Summary: {docs[i][:240]}{'…' if len(docs[i])>240 else ''}")
            bump_access_count(ids)

    if args.chat:
        interactive_chat()

if __name__ == "__main__":
    main()