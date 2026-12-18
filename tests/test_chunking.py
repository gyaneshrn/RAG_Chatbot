import unittest

from app.ingestion.chunking.splitter import chunk_text


class ChunkTextTests(unittest.TestCase):
    def test_splits_oversized_paragraphs_without_losing_words(self):
        text = " ".join(f"word{i}" for i in range(100))

        chunks = chunk_text(text, chunk_size=25)

        self.assertTrue(chunks)
        self.assertTrue(all(len(chunk) <= 25 for chunk in chunks))
        self.assertEqual(" ".join(chunks).split(), text.split())

    def test_rejects_non_positive_chunk_size(self):
        with self.assertRaises(ValueError):
            chunk_text("text", chunk_size=0)


if __name__ == "__main__":
    unittest.main()
