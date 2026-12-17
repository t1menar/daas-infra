"""Поведение llm-mock: фикстуры, скрипт, sequence, ошибки, логи."""

from __future__ import annotations

import json
import threading
from pathlib import Path

import pytest
from helpers import FIXTURES, content_json, make_client, post_chat
from jsonschema import Draft202012Validator

from catalog import Catalog

ROOT = Path(__file__).resolve().parents[3]
SCHEMAS = ROOT / "docs" / "contracts" / "llm"


def _load(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def test_health() -> None:
    response = make_client().get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_project_map_passes_schema_and_ignores_authorization() -> None:
    client = make_client()
    response = post_chat(
        client,
        "project_map",
        extra_headers={"Authorization": "Bearer super-secret-token"},
    )
    assert response.status_code == 200
    assert response.json()["object"] == "chat.completion"
    assert response.json()["id"].startswith("chatcmpl-")
    parsed = content_json(response)
    schema = _load(SCHEMAS / "project_map.schema.json")
    Draft202012Validator(schema).validate(parsed)
    assert "super-secret-token" not in response.text


def test_checkout_key_beats_generic_integrations() -> None:
    client = make_client()
    response = post_chat(client, "integrations", key="checkout", role="ANALYSIS")
    parsed = content_json(response)
    specific = _load(FIXTURES / "checkout" / "integrations.json")
    generic = _load(FIXTURES / "integrations.json")
    assert parsed == specific
    assert parsed != generic


def test_unknown_key_uses_generic_file() -> None:
    client = make_client()
    response = post_chat(client, "project_map", key="no-such-service")
    assert content_json(response) == _load(FIXTURES / "project_map.json")


def test_checkout_documents_and_triage() -> None:
    client = make_client()
    documentation = content_json(post_chat(client, "documentation", key="checkout"))
    assert documentation == _load(FIXTURES / "checkout" / "documentation.json")
    assert "заказ" in json.dumps(documentation, ensure_ascii=False)
    triage = content_json(post_chat(client, "triage", key="checkout"))
    assert triage["class"] == "local"
    generic_triage = content_json(post_chat(client, "triage"))
    assert generic_triage["class"] == "cosmetic"
    edited = content_json(post_chat(client, "minimal_edit", key="checkout"))
    assert edited == _load(FIXTURES / "checkout" / "minimal_edit.json")


@pytest.mark.parametrize(
    ("error", "status"),
    [("429", 429), ("500", 500), ("401", 401), ("403", 403), ("timeout", 504)],
)
def test_error_header_then_fixture(error: str, status: int) -> None:
    client = make_client()
    failed = post_chat(client, "project_map", error=error)
    assert failed.status_code == status
    assert failed.json()["error"]["code"] == error
    restored = post_chat(client, "project_map")
    assert restored.status_code == 200
    assert content_json(restored) == _load(FIXTURES / "project_map.json")


def test_invalid_json_then_fixture() -> None:
    client = make_client()
    failed = post_chat(client, "project_map", error="invalid_json")
    assert failed.status_code == 200
    with pytest.raises(json.JSONDecodeError):
        content_json(failed)
    restored = post_chat(client, "project_map")
    assert content_json(restored)["name"]


def test_schema_fail_does_not_match_documentation_schema() -> None:
    client = make_client()
    failed = post_chat(client, "documentation", error="schema_fail", role="ANALYSIS")
    parsed = content_json(failed)
    schema = _load(SCHEMAS / "documentation.schema.json")
    errors = list(Draft202012Validator(schema).iter_errors(parsed))
    assert errors
    restored = post_chat(client, "documentation", role="ANALYSIS")
    Draft202012Validator(schema).validate(content_json(restored))


def test_script_schema_fail_once_then_delete() -> None:
    client = make_client()
    posted = client.post(
        "/__mock/script",
        json={
            "items": [{"model_role": "ANALYSIS", "schema": "documentation", "error": "schema_fail"}]
        },
    )
    assert posted.status_code == 200
    assert posted.json()["items"][0]["error"] == "schema_fail"
    first = post_chat(client, "documentation", role="ANALYSIS")
    assert content_json(first) == {"schema_fail": True}
    second = post_chat(client, "documentation", role="ANALYSIS")
    assert "sections" in content_json(second)
    other = post_chat(client, "project_map", role="ANALYSIS")
    assert content_json(other)["name"]
    deleted = client.delete("/__mock/script")
    assert deleted.status_code == 200
    assert client.get("/__mock/script").json() == {"items": []}


def test_header_does_not_consume_script() -> None:
    client = make_client()
    client.post(
        "/__mock/script",
        json={"items": [{"model_role": "ANALYSIS", "schema": "project_map", "error": "429"}]},
    )
    blocked = post_chat(client, "project_map", role="ANALYSIS", error="500")
    assert blocked.status_code == 500
    queued = post_chat(client, "project_map", role="ANALYSIS")
    assert queued.status_code == 429
    assert client.get("/__mock/script").json()["items"] == []


def test_script_replaces_queue_and_matches_key() -> None:
    client = make_client()
    client.post(
        "/__mock/script",
        json={"items": [{"schema": "project_map", "error": "401"}]},
    )
    client.post(
        "/__mock/script",
        json={
            "items": [
                {"key": "checkout", "schema": "integrations", "fixture": "project_map"},
                {"model_role": "FAST", "schema": "triage", "error": "403"},
            ]
        },
    )
    keyed = post_chat(client, "integrations", key="checkout", role="ANALYSIS")
    assert content_json(keyed) == _load(FIXTURES / "project_map.json")
    missed = post_chat(client, "integrations", key="inventory", role="ANALYSIS")
    assert content_json(missed) == _load(FIXTURES / "inventory" / "integrations.json")
    forbidden = post_chat(client, "triage", role="FAST")
    assert forbidden.status_code == 403


def test_embeddings_checkout_and_error_header() -> None:
    client = make_client()
    first = client.post("/v1/embeddings", json={"model": "timeweb/bge-m3", "input": "checkout"})
    assert first.status_code == 200
    vector = first.json()["data"][0]["embedding"]
    assert len(vector) == 1024
    second = client.post("/v1/embeddings", json={"model": "timeweb/bge-m3", "input": "checkout"})
    assert second.json()["data"][0]["embedding"] == vector
    pair = client.post("/v1/embeddings", json={"model": "m", "input": ["a", "b"]})
    assert [row["index"] for row in pair.json()["data"]] == [0, 1]
    assert len(pair.json()["data"][1]["embedding"]) == 1024
    limited = client.post(
        "/v1/embeddings",
        json={"model": "m", "input": "checkout"},
        headers={"X-Daas-Mock-Error": "429"},
    )
    assert limited.status_code == 429
    invalid = client.post(
        "/v1/embeddings",
        json={"model": "m", "input": "checkout"},
        headers={"X-Daas-Mock-Error": "invalid_json"},
    )
    with pytest.raises(json.JSONDecodeError):
        invalid.json()
    short = client.post(
        "/v1/embeddings",
        json={"model": "m", "input": "checkout"},
        headers={"X-Daas-Mock-Error": "schema_fail"},
    )
    assert short.json()["data"][0]["embedding"] == [0.0]
    again = client.post("/v1/embeddings", json={"model": "m", "input": "checkout"})
    assert len(again.json()["data"][0]["embedding"]) == 1024


@pytest.mark.parametrize(
    ("payload", "field"),
    [
        ({}, "model"),
        (
            {"model": "m", "messages": [{"role": "user", "content": "x"}], "response_format": {}},
            "response_format",
        ),
        (
            {"model": "", "messages": [{"role": "user", "content": "x"}], "response_format": {}},
            "model",
        ),
        (
            {
                "model": "m",
                "messages": [],
                "response_format": {"json_schema": {"name": "project_map"}},
            },
            "messages",
        ),
        (
            {
                "model": "m",
                "messages": [{"role": "user", "content": "x"}],
                "response_format": {"json_schema": {"name": "../secret"}},
            },
            "response_format",
        ),
    ],
)
def test_chat_validation(payload: dict[str, object], field: str) -> None:
    response = make_client().post("/v1/chat/completions", json=payload)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["details"]["field"] == field


def test_bad_headers_and_body() -> None:
    client = make_client()
    role = post_chat(client, "project_map", role="NOPE")
    assert role.status_code == 400
    key = post_chat(client, "project_map", key="../secret")
    assert key.status_code == 400
    error = post_chat(client, "project_map", error="418")
    assert error.status_code == 400
    empty = client.post(
        "/v1/chat/completions", content=b"", headers={"content-type": "application/json"}
    )
    assert empty.status_code == 400
    broken = client.post(
        "/v1/embeddings",
        content=b"{",
        headers={"content-type": "application/json"},
    )
    assert broken.status_code == 400
    missing_input = client.post("/v1/embeddings", json={"model": "m"})
    assert missing_input.status_code == 400


def test_missing_fixture() -> None:
    response = post_chat(make_client(), "no_such_schema")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "MOCK_FIXTURE_NOT_FOUND"


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"items": "nope"},
        {"items": [1]},
        {"items": [{"error": "nope"}]},
        {"items": [{"error": "429", "fixture": "project_map"}]},
        {"items": [{"fixture": "../x"}]},
        {"extra": True, "items": []},
        [],
    ],
)
def test_script_validation(body: object) -> None:
    response = make_client().post("/__mock/script", json=body)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_log_shape_hides_prompt_and_keeps_trace(capsys: pytest.CaptureFixture[str]) -> None:
    client = make_client(level="info")
    marker = "prompt-marker-xyz"
    response = post_chat(client, "project_map", role="ANALYSIS", trace="trace-1", content=marker)
    assert response.status_code == 200
    lines = [line for line in capsys.readouterr().out.splitlines() if line.startswith("{")]
    assert lines
    event = json.loads(lines[-1])
    assert set(event) >= {"ts", "level", "service", "msg"}
    assert event["service"] == "llm-mock"
    assert event["level"] == "info"
    assert event["trace_id"] == "trace-1"
    assert event["schema"] == "project_map"
    assert event["ts"].endswith("Z")
    assert marker not in lines[-1]
    assert "Bearer" not in lines[-1]


def test_warn_level_drops_info(capsys: pytest.CaptureFixture[str]) -> None:
    client = make_client(level="warn")
    assert post_chat(client, "project_map").status_code == 200
    assert capsys.readouterr().out == ""


def test_sequence_role_overrides_file_and_repeats_last(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    (root).mkdir()
    (root / "project_map.json").write_text(
        json.dumps({"name": "file", "ok": True}),
        encoding="utf-8",
    )
    (root / "project_map.sequence.json").write_text(
        json.dumps(
            [
                {"error": "429", "model_role": "ANALYSIS"},
                {"error": "500", "model_role": "ANALYSIS"},
                {"name": "seq", "model_role": "FAST"},
            ]
        ),
        encoding="utf-8",
    )
    client = make_client(root)
    assert post_chat(client, "project_map", role="ANALYSIS").status_code == 429
    assert post_chat(client, "project_map", role="ANALYSIS").status_code == 500
    assert post_chat(client, "project_map", role="ANALYSIS").status_code == 500
    fast = content_json(post_chat(client, "project_map", role="FAST"))
    assert fast == {"name": "seq"}
    plain = content_json(post_chat(client, "project_map"))
    assert plain == {"name": "file", "ok": True}


def test_unscoped_sequence_when_file_missing(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    root.mkdir()
    (root / "project_map.sequence.json").write_text(
        json.dumps([{"name": "one"}, {"name": "two"}]),
        encoding="utf-8",
    )
    client = make_client(root)
    assert content_json(post_chat(client, "project_map")) == {"name": "one"}
    assert content_json(post_chat(client, "project_map")) == {"name": "two"}
    assert content_json(post_chat(client, "project_map")) == {"name": "two"}


def test_key_sequence_preferred(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    (root / "checkout").mkdir(parents=True)
    (root / "project_map.sequence.json").write_text(
        json.dumps([{"name": "generic"}]), encoding="utf-8"
    )
    (root / "checkout" / "project_map.sequence.json").write_text(
        json.dumps([{"name": "keyed"}]),
        encoding="utf-8",
    )
    client = make_client(root)
    assert content_json(post_chat(client, "project_map", key="checkout")) == {"name": "keyed"}


def test_broken_fixture_is_internal_without_details(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    root.mkdir()
    (root / "project_map.json").write_text("[", encoding="utf-8")
    response = post_chat(make_client(root), "project_map")
    assert response.status_code == 500
    body = response.json()
    assert body["error"]["code"] == "INTERNAL"
    assert body["error"]["message"] == "Внутренняя ошибка"
    assert "Expecting" not in response.text


def test_script_fixture_missing(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    root.mkdir()
    (root / "project_map.json").write_text(json.dumps({"name": "n"}), encoding="utf-8")
    client = make_client(root)
    client.post("/__mock/script", json={"items": [{"fixture": "absent"}]})
    response = post_chat(client, "project_map")
    assert response.status_code == 404


def test_sequence_escape_does_not_read_outside(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    root.mkdir()
    secret = tmp_path / "secret.json"
    secret.write_text(json.dumps({"name": "super-secret-token"}), encoding="utf-8")
    (root / "project_map.sequence.json").write_text(
        json.dumps([{"fixture": "foo/../../secret"}]),
        encoding="utf-8",
    )
    response = post_chat(make_client(root), "project_map")
    assert "super-secret-token" not in response.text
    assert response.status_code in {404, 500}


def test_concurrent_script_pops_each_item_once(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    root.mkdir()
    (root / "project_map.json").write_text(json.dumps({"name": "file"}), encoding="utf-8")
    catalog = Catalog(root)
    from mockscript import parse_script

    catalog.replace_script(
        parse_script({"items": [{"schema": "project_map", "error": "429"} for _ in range(30)]})
    )
    statuses: list[str] = []
    lock = threading.Lock()

    def worker() -> None:
        for _ in range(10):
            decision = catalog.resolve_chat("ANALYSIS", "project_map", "", None)
            with lock:
                statuses.append(decision.kind if decision.kind != "error" else decision.error or "")

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert statuses.count("429") == 30
    assert statuses.count("json") == 10


def test_empty_script_clears_previous(tmp_path: Path) -> None:
    root = tmp_path / "fixtures"
    root.mkdir()
    (root / "project_map.json").write_text(json.dumps({"name": "file"}), encoding="utf-8")
    client = make_client(root)
    client.post("/__mock/script", json={"items": [{"error": "429"}]})
    client.post("/__mock/script", json={"items": []})
    assert post_chat(client, "project_map").status_code == 200


def test_bad_trace_is_not_logged(capsys: pytest.CaptureFixture[str]) -> None:
    client = make_client(level="info")
    post_chat(client, "project_map", trace="bad trace\n{")
    logged = capsys.readouterr().out
    assert "bad trace" not in logged
    event = json.loads([line for line in logged.splitlines() if line.startswith("{")][-1])
    assert "trace_id" not in event
