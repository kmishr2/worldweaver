import hashlib
import math
import re

EMBEDDING_DIMENSIONS = 64
MAX_CHUNK_WORDS = 120
CHUNK_OVERLAP_WORDS = 24


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def chunk_text(text: str) -> list[str]:
    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    step = MAX_CHUNK_WORDS - CHUNK_OVERLAP_WORDS

    for start in range(0, len(words), step):
        chunk_words = words[start : start + MAX_CHUNK_WORDS]
        chunks.append(" ".join(chunk_words))
        if start + MAX_CHUNK_WORDS >= len(words):
            break

    return chunks


def create_local_embedding(text: str) -> list[float]:
    vector = [0.0] * EMBEDDING_DIMENSIONS

    for token in tokenize(text):
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % EMBEDDING_DIMENSIONS
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign

    magnitude = math.sqrt(sum(value * value for value in vector))
    if magnitude == 0:
        return vector

    return [value / magnitude for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        return 0.0

    return sum(left_value * right_value for left_value, right_value in zip(left, right))

