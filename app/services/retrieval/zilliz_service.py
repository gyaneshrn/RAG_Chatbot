from typing import TypedDict

from app.db.zilliz import search
from app.services.retrieval.embeddings import embed_query


class KnowledgeResult(TypedDict):
    content: str
    source: str
    score: float


def search_enterprise_knowledge(query: str, limit: int = 10) -> list[KnowledgeResult]:
    matches = search(embed_query(query), limit=limit)
    documents: list[KnowledgeResult] = []

    for match in matches:
        entity = match.get("entity", {})
        if not isinstance(entity, dict):
            entity = {}

        text = entity.get("text", match.get("text", ""))
        if text:
            source = entity.get("source", match.get("source", "Unknown"))
            distance = match.get("distance", 0.0)
            documents.append({
                "content": str(text),
                "source": str(source),
                "score": float(distance),
            })

    return documents
