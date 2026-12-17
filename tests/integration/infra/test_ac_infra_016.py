"""AC-INFRA-016. Ключ checkout берет свой integrations.json."""

from __future__ import annotations

import json
from pathlib import Path

from mock_client import content_json, make_client, post_chat

ROOT = Path(__file__).resolve().parents[3]
FIX = ROOT / "mocks" / "llm-mock" / "fixtures"


def test_ac_infra_016_checkout_key_and_fallback() -> None:
    client = make_client()
    keyed = content_json(post_chat(client, "integrations", key="checkout"))
    specific = json.loads((FIX / "checkout" / "integrations.json").read_text(encoding="utf-8"))
    generic = json.loads((FIX / "integrations.json").read_text(encoding="utf-8"))
    assert keyed == specific
    assert keyed != generic

    fallback = content_json(post_chat(client, "integrations", key="missing-key"))
    assert fallback == generic
