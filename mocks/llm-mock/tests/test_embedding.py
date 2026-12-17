"""Сверка детерминированного вектора с алгоритмом из docs/data/qdrant.md."""

from __future__ import annotations

import hashlib
import math
import struct

from embedding import deterministic_embedding, normalize, texts_from_input


def reference_embedding(text: str, dim: int = 1024) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    blocks = b""
    counter = 0
    while len(blocks) < dim * 4:
        blocks += hashlib.sha256(digest + struct.pack(">I", counter)).digest()
        counter += 1
    values: list[float] = []
    for index in range(dim):
        raw = struct.unpack(">I", blocks[index * 4 : index * 4 + 4])[0]
        values.append((raw / 4294967296) * 2 - 1)
    norm = math.sqrt(sum(item * item for item in values))
    if norm == 0:
        return [1.0] + [0.0] * (dim - 1)
    return [item / norm for item in values]


def test_checkout_matches_reference_and_length() -> None:
    got = deterministic_embedding("checkout")
    expected = reference_embedding("checkout")
    assert len(got) == 1024
    assert got == expected
    norm = math.sqrt(sum(item * item for item in got))
    assert math.isclose(norm, 1.0, rel_tol=1e-9, abs_tol=1e-9)


def test_dim_one_uses_first_sha256_block() -> None:
    digest = hashlib.sha256(b"checkout").digest()
    block = hashlib.sha256(digest + struct.pack(">I", 0)).digest()
    raw = struct.unpack(">I", block[:4])[0]
    value = (raw / 2**32) * 2 - 1
    expected = 1.0 if value == 0 else value / abs(value)
    assert deterministic_embedding("checkout", dim=1) == [expected]


def test_text_is_not_trimmed() -> None:
    assert deterministic_embedding("checkout") != deterministic_embedding("checkout ")
    assert deterministic_embedding("checkout") != deterministic_embedding("Checkout")


def test_same_text_is_stable() -> None:
    assert deterministic_embedding("Заказ") == deterministic_embedding("Заказ")


def test_normalize_zero_vector() -> None:
    assert normalize([0.0, 0.0, 0.0]) == [1.0, 0.0, 0.0]
    assert normalize([]) == []


def test_normalize_scales() -> None:
    assert normalize([3.0, 4.0]) == [0.6, 0.8]


def test_texts_from_input() -> None:
    assert texts_from_input("checkout") == ["checkout"]
    assert texts_from_input(["a", "b"]) == ["a", "b"]
    assert texts_from_input("") == [""]
    assert texts_from_input([]) is None
    assert texts_from_input([1]) is None
    assert texts_from_input(None) is None
