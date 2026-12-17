"""AC-INFRA-006. Заголовок ошибки действует на один запрос."""

from __future__ import annotations

import json

import pytest

from mock_client import content_json, make_client, post_chat


@pytest.mark.parametrize(
    ("error", "status"),
    [("429", 429), ("500", 500), ("timeout", 504), ("invalid_json", 200)],
)
def test_ac_infra_006_error_then_fixture(error: str, status: int) -> None:
    client = make_client()
    failed = post_chat(client, "project_map", error=error)
    assert failed.status_code == status
    if error == "invalid_json":
        with pytest.raises(json.JSONDecodeError):
            content_json(failed)
    else:
        assert failed.json()["error"]["code"] == error
    restored = post_chat(client, "project_map")
    assert restored.status_code == 200
    assert "name" in content_json(restored)
