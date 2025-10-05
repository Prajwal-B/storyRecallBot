import re
from typing import List, Tuple

STOPWORDS = set([
    "The","A","An","And","Or","But","If","In","On","At","To","For","From","By","Of",
    "He","She","They","We","I","It","His","Her","Their","Our","You","Your",
])

def simple_title_from_text(text: str) -> str:
    first_line = text.strip().splitlines()[0] if text.strip().splitlines() else ""
    if len(first_line.split()) >= 2 and len(first_line) <= 80:
        return first_line.strip().rstrip(".")
    return " ".join(text.strip().split()[:6]).rstrip(".")

def extract_characters(text: str) -> List[str]:
    candidates = re.findall(r"(?<![\.!?]\s)(\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", text)
    candidates += re.findall(r"\b([A-Z][a-z]+\s+[A-Z][a-z]+)\b", text)
    names = []
    for c in candidates:
        tokens = c.split()
        if all(t[0].isupper() and t not in STOPWORDS for t in tokens):
            if c not in names:
                names.append(c)
    return names[:8]

def extract_events_and_themes(text: str) -> Tuple[List[str], List[str]]:
    keywords = {
        "battle":"Conflict", "rescue":"Bravery", "search":"Investigation",
        "mystery":"Mystery", "dragon":"Fantasy", "castle":"Adventure",
        "betrayal":"Trust", "friendship":"Friendship", "love":"Romance",
        "revenge":"Revenge", "robot":"Sci-Fi", "spaceship":"Sci-Fi",
        "murder":"Crime", "detective":"Investigation", "thief":"Crime",
        "quest":"Adventure", "trial":"Justice",
    }
    events, themes = [], set()
    low = text.lower()
    for k,v in keywords.items():
        if k in low:
            events.append(k.capitalize())
            themes.add(v)
    events = list(dict.fromkeys(events))[:10]
    return events, list(themes)[:6]

def summarize(text: str, max_chars: int = 300) -> str:
    parts = re.split(r"(?<=[\.!?])\s+", text.strip())
    if len(parts) >= 2:
        s = " ".join(parts[:2])
        return (s[:max_chars] + "…") if len(s) > max_chars else s
    return (text[:max_chars] + "…") if len(text) > max_chars else text