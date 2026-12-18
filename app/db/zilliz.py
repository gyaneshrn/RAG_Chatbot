from pymilvus import MilvusClient
from app.config import settings

_client: MilvusClient | None = None


def get_client() -> MilvusClient:
    global _client
    if _client is None:
        if not settings.ZILLIZ_URI or not settings.ZILLIZ_TOKEN:
            raise RuntimeError("Set ZILLIZ_URI and ZILLIZ_TOKEN to connect to Zilliz Cloud.")
        _client = MilvusClient(uri=settings.ZILLIZ_URI, token=settings.ZILLIZ_TOKEN)
    return _client


def collection_exists() -> bool:
    return get_client().has_collection(collection_name=settings.ZILLIZ_COLLECTION)


def create_collection(dimension: int) -> None:
    get_client().create_collection(
        collection_name=settings.ZILLIZ_COLLECTION,
        dimension=dimension,
        primary_field_name="primary_key",
        id_type="int",
        metric_type="COSINE",
    )


def drop_collection():
    get_client().drop_collection(collection_name=settings.ZILLIZ_COLLECTION)


def upsert(data: list[dict]) -> dict:
    return get_client().upsert(
        collection_name=settings.ZILLIZ_COLLECTION,
        data=data,
    )


def search(query_vector: list[float], limit: int = 5) -> list[dict]:
    results = get_client().search(
        collection_name=settings.ZILLIZ_COLLECTION,
        data=[query_vector],
        limit=limit,
        output_fields=["text", "source", "source_type"],
    )
    return results[0] if results else []