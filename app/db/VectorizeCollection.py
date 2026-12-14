import requests

class VectorizeCollection:
    """Qdrant-shaped wrapper over the Vectorize REST API."""

    def __init__(self, account_id: str, api_key: str, index: str):
        self.base = f"https://api.cloudflare.com/client/v4/accounts/{account_id}"
        self.index = index
        self.s = requests.Session()
        self.s.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    def _post(self, path: str, body: dict) -> dict:
        r = self.s.post(f"{self.base}{path}", json=body, timeout=60)
        payload = r.json()
        if not payload.get("success"):
            raise RuntimeError(payload.get("errors"))
        return payload["result"]

    # --- equivalent of create_collection ---
    def create(self, dimensions: int = 768, metric: str = "cosine") -> dict:
        return self._post("/vectorize/v2/indexes", {
            "name": self.index,
            "config": {"dimensions": dimensions, "metric": metric},
        })

    # --- equivalent of client.upsert(points=[...]) ---
    def upsert(self, points: list[dict]) -> dict:
        # points: [{"id": "doc-1", "vector": [...768 floats...], "payload": {...}}]
        vectors = [
            {"id": p["id"], "values": p["vector"], "metadata": p.get("payload", {})}
            for p in points
        ]
        return self._post(f"/vectorize/v2/indexes/{self.index}/upsert",
                          {"vectors": vectors})

    # --- equivalent of client.search(query_vector, limit=5) ---
    def search(self, query_vector: list[float], limit: int = 5) -> list[dict]:
        result = self._post(f"/vectorize/v2/indexes/{self.index}/query", {
            "vector": query_vector,
            "topK": limit,
            "returnMetadata": "all",
            "returnValues": False,
        })
        return result.get("matches", [])
