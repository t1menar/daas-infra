"""AC-INFRA-021. Скрипт schema_fail один раз, DELETE и коды 401/403."""

from __future__ import annotations

from mock_client import content_json, make_client, post_chat


def test_ac_infra_021_script_delete_and_auth_codes() -> None:
    client = make_client()
    posted = client.post(
        "/__mock/script",
        json={
            "items": [
                {
                    "model_role": "ANALYSIS",
                    "schema": "documentation",
                    "error": "schema_fail",
                }
            ]
        },
    )
    assert posted.status_code == 200
    first = post_chat(client, "documentation", role="ANALYSIS")
    assert content_json(first) == {"schema_fail": True}
    second = post_chat(client, "documentation", role="ANALYSIS")
    assert "sections" in content_json(second)

    deleted = client.delete("/__mock/script")
    assert deleted.status_code == 200
    assert client.get("/__mock/script").json() == {"items": []}

    denied = post_chat(client, "documentation", error="401")
    assert denied.status_code == 401
    forbidden = post_chat(client, "documentation", error="403")
    assert forbidden.status_code == 403
    restored = post_chat(client, "documentation")
    assert "sections" in content_json(restored)
