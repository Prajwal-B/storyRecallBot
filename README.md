# Story Recall Bot

This repository contains the Story Recall Bot:

- **Encoding**: Convert raw story text into a structured `MemoryObject`
- **Embeddings**: Generate vector representations using Sentence-Transformers
- **Memory Store (LTM)**: Persist to **ChromaDB**
- **Retrieval**: Semantic search over stored memories
- **CLI Demo**: Ingest sample stories and run queries

## Setup

```bash
python -m venv venv
# Windows:
venv\Scripts\activate

pip install -r requirements.txt
```

> If `spacy` is installed, you do not need to download models for this milestone.
> The schema extractor here uses light, rule-based heuristics (no external models).

## Run Demo

```bash
python -m src.main --ingest data/test_stories --query "Tell me about the dragon"
```

or interactive:

```bash
python -m src.main --ingest data/test_stories --chat
```
