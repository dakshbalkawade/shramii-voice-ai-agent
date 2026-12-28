import json
import re
from pathlib import Path

KB_PATH = Path(__file__).resolve().parents[1] / "data" / "faq_prices.json"

def _tokens(text):
    return set(re.findall(r"[a-z0-9]+|[\u0900-\u097F]+", text.lower()))

def retrieve(question: str, min_score: float = 0.18):
    """Small transparent lexical retriever over the authored FAQ/price-list chunks."""
    chunks = json.loads(KB_PATH.read_text(encoding="utf-8"))["entries"]
    q = _tokens(question)
    ranked = []
    for item in chunks:
        terms = _tokens(item["question"] + " " + " ".join(item["keywords"]))
        score = len(q & terms) / max(1, len(q | terms))
        ranked.append((score, item))
    ranked.sort(key=lambda x: x[0], reverse=True)
    if not ranked or ranked[0][0] < min_score:
        return {"found": False, "score": ranked[0][0] if ranked else 0.0, "answer": None}
    return {"found": True, "score": round(ranked[0][0], 3), "source": ranked[0][1]["id"],
            "answer": ranked[0][1]["answer"]}

def answer_from_knowledge(question: str):
    result = retrieve(question)
    if result["found"]:
        return result
    return {"found": False, "score": result["score"], "answer":
            "I don't have verified information for that question. I'll pass it to a human support representative."}
