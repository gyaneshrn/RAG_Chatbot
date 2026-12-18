import unittest
from unittest.mock import patch

from app.services.retrieval import embeddings


class FakeGemini:
    def __init__(self):
        self.calls = 0

    def embed_documents(self, batch):
        self.calls += 1
        if self.calls == 1:
            raise RuntimeError("RESOURCE_EXHAUSTED {'retryDelay': '7s'}")
        return [[0.0] * 3072 for _ in batch]


class EmbeddingRetryTests(unittest.TestCase):
    def test_waits_for_server_retry_delay(self):
        model = FakeGemini()
        with (
            patch.object(embeddings, "_model_type", "gemini"),
            patch.object(embeddings, "_active_model", model),
            patch.object(embeddings.time, "sleep") as sleep,
            patch.object(embeddings.logfire, "warning"),
        ):
            vectors = embeddings._embed_batch(["text"])

        self.assertEqual(len(vectors[0]), 3072)
        sleep.assert_called_once_with(7.0)


if __name__ == "__main__":
    unittest.main()
