"""Whiteboard #142 hardening: auth gates, sandbox traversal, security headers."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from zoth_relay.server import create_app

ROOT = Path(__file__).resolve().parents[1]


def H(t):
    return {"Authorization": f"Bearer {t}"}


@pytest.fixture
def hclient(env):
    with TestClient(create_app(env["cfg"])) as c:
        yield c


def test_unauthenticated_and_bad_token_never_500(hclient):
    bad = {"Authorization": "Bearer zr_nope_" + "x" * 40}
    for method, url, kwargs in [
        ("get", "/v1/status", {}),
        ("get", "/status", {}),
        ("get", "/v1/agents", {}),
        ("get", "/file?path=x", {}),
        ("post", "/file", {"json": {"path": "x", "content": "y"}}),
        ("post", "/v1/exec/run", {"json": {"command": ["echo", "hi"]}}),
        ("post", "/v1/guide/turn", {"json": {"text": "hi"}}),
    ]:
        for headers in ({}, bad):
            r = hclient.request(method, url, headers=headers, **kwargs)
            assert r.status_code in (401, 403), f"{method} {url} -> {r.status_code}"


def test_authed_traversal_blocked_and_audited(hclient, env):
    tok = H(env["tok"]["alpha"])
    for target in ["../../outside.txt", "..%2f..%2foutside.txt", "/etc/hostname"]:
        r = hclient.get("/file", params={"path": target}, headers=tok)
        assert r.status_code in (400, 403, 404), f"{target} -> {r.status_code}"
    r = hclient.get("/dir", params={"path": str(env["tmp"] / "ws" / "..")}, headers=tok)
    assert r.status_code in (400, 403, 404)


def test_dot_segment_working_directory_rejected(hclient, env):
    tok = H(env["tok"]["admin"])
    r = hclient.post("/v1/exec/run", json={"command": "echo hi", "working_directory": ".."}, headers=tok)
    assert r.status_code in (400, 403, 404, 422)
    r = hclient.post("/v1/exec/run", json={"command": "echo hi", "working_directory": "/tmp"}, headers=tok)
    assert r.status_code == 403


def test_security_headers_on_all_surfaces(hclient, env):
    tok = H(env["tok"]["alpha"])
    r = hclient.get("/status", headers=tok)
    assert r.status_code == 200
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("referrer-policy") == "no-referrer"
    r = hclient.get("/")
    assert r.status_code == 200
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert "frame-ancestors" in r.headers.get("content-security-policy", "")
    assert "x-frame-options" not in {k.lower() for k in r.headers}
    r = hclient.get("/status")
    assert r.status_code == 401
    assert r.headers.get("x-content-type-options") == "nosniff"


def test_oversize_file_write_rejected_at_transport(hclient, env):
    tok = H(env["tok"]["alpha"])
    r = hclient.post("/file", json={"path": "big.bin", "content": "x" * 11_000_001}, headers=tok)
    assert r.status_code == 422


def test_ui_has_no_inline_handlers_and_delegates() -> None:
    html = (ROOT / "public" / "index.html").read_text(encoding="utf-8")
    import re
    assert not re.search(r"onclick\s*=", html), "zero inline onclick allowed"
    assert "document.addEventListener('click'" in html, "delegated click listener required"
    for action in ("copy-sol", "toggle-theme", "audit-batch", "openapi-schema", "load-forkbomb", "copy-report"):
        assert f'data-action="{action}"' in html, f"missing delegated action: {action}"


def test_source_has_no_wildcard_cors_or_xfo() -> None:
    src = (ROOT / "zoth_relay" / "server.py").read_text(encoding="utf-8")
    assert 'Access-Control-Allow-Origin", "*"' not in src
    assert 'Access-Control-Allow-Origin: "*"' not in src
    # No X-Frame-Options header is ever SET (comments discussing the rule are fine).
    assert '"X-Frame-Options":' not in src
    assert "'X-Frame-Options'" not in src
    assert "X-Frame-Options', " not in src
