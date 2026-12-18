import textwrap
from typing import List
import logfire


def chunk_text(text: str, chunk_size: int = 1500) -> List[str]:
    """
    Split on paragraphs, then wrap oversized paragraphs to the maximum size.
    """
    if chunk_size < 1:
        raise ValueError("chunk_size must be greater than zero.")

    with logfire.span("✂️ Text Chunking", text_length=len(text)):
        if not text.strip():
            return []

        chunks = []
        current_chunk = ""

        for paragraph in text.split("\n\n"):
            paragraph = paragraph.strip()
            if not paragraph:
                continue

            parts = textwrap.wrap(
                paragraph,
                width=chunk_size,
                break_long_words=True,
                break_on_hyphens=False,
            )
            for part in parts:
                candidate = f"{current_chunk}\n\n{part}" if current_chunk else part
                if len(candidate) <= chunk_size:
                    current_chunk = candidate
                else:
                    if current_chunk:
                        chunks.append(current_chunk)
                    current_chunk = part

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        logfire.info(f"✅ Generated {len(chunks)} chunks")
        return chunks