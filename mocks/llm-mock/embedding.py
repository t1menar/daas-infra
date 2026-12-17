"""Детерминированный dense-вектор 1024. Алгоритм общий с analyzer и llm-bridge."""

from __future__ import annotations

import hashlib
import math
import struct


def deterministic_embedding(text: str, dim: int = 1024) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    blocks = bytearray()
    counter = 0
    need = dim * 4
    while len(blocks) < need:
        blocks += hashlib.sha256(digest + struct.pack(">I", counter)).digest()
        counter += 1
    values: list[float] = []
    for index in range(dim):
        start = index * 4
        (raw,) = struct.unpack(">I", bytes(blocks[start : start + 4]))
        values.append((raw / 2**32) * 2 - 1)
    return normalize(values)


def normalize(values: list[float]) -> list[float]:
    norm = math.sqrt(sum(item * item for item in values))
    if norm == 0.0:
        if not values:
            return []
        return [1.0, *([0.0] * (len(values) - 1))]
    return [item / norm for item in values]


def texts_from_input(value: object) -> list[str] | None:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list) and value and all(isinstance(item, str) for item in value):
        return [item for item in value if isinstance(item, str)]
    return None
