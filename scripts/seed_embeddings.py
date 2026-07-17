"""Seed game_embeddings with a small golf coaching knowledge base.

Asks the LLM itself for ~15-20 short swing-fault/fix chunks, embeds each via
the LLM Provider Port, inserts with game_id="golf". One manual run before
the demo — not a live ingestion pipeline (explicitly cut from v1 scope).
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.models import GameEmbedding
from app.db.session import SessionLocal
from app.llm.openai_adapter import get_llm_provider

GENERATE_PROMPT = """Generate 18 short, distinct golf coaching knowledge chunks.
Cover common faults: slice, hook, chunking, thinning, three-putting, shanking,
poor tempo, over-the-top swing, early extension, weak grip. For each, give a
1-2 sentence description of the fault and its most common fix, in a coach's
voice. Return ONLY a JSON array of strings, no other text."""


def main() -> None:
    llm = get_llm_provider()

    result = llm.generate(
        system="You are a golf coaching content generator. Output only valid JSON.",
        messages=[{"role": "user", "content": GENERATE_PROMPT}],
    )
    content = result["content"].strip()
    if content.startswith("```"):
        content = content.strip("`")
        if content.startswith("json"):
            content = content[4:]
    chunks = json.loads(content)
    print(f"Generated {len(chunks)} knowledge chunks.")

    embeddings = llm.embed(chunks)
    print(f"Embedded {len(embeddings)} chunks (dim={len(embeddings[0])}).")

    db = SessionLocal()
    try:
        db.query(GameEmbedding).filter(GameEmbedding.game_id == "golf").delete()
        for chunk, vector in zip(chunks, embeddings):
            db.add(GameEmbedding(game_id="golf", content=chunk, embedding=vector))
        db.commit()
        print(f"Inserted {len(chunks)} rows into game_embeddings (game_id=golf).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
