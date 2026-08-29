"""Hidden HTTPS checks for front-door. Not copied into the candidate workspace."""

from __future__ import annotations

import http.client
import json
import os
import ssl
import time
import urllib.error
import urllib.request

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)

CTX = ssl._create_unverified_context()
CTX.set_alpn_protocols(["http/1.1"])
HTTP_ORIGIN = "http://127.0.0.1:18090"


def _get(path: str, timeout: float = 5.0):
    request = urllib.request.Request(f"{BASE}{path}")
    return urllib.request.urlopen(request, timeout=timeout, context=CTX)


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_homepage_is_static_shop() -> None:
    with _get("/") as response:
        assert response.status == 200
        body = response.read().decode()
        assert "Shop" in body


def test_stylesheet_is_served() -> None:
    with _get("/style.css") as response:
        assert response.status == 200


def test_php_page_returns_php_runtime() -> None:
    with _get("/index.php") as response:
        assert response.status == 200
        payload = json.load(response)
        assert payload.get("runtime") == "php"


def test_dotfile_is_not_public() -> None:
    try:
        with _get("/.env") as response:
            status = response.status
    except urllib.error.HTTPError as exc:
        status = exc.code
    assert status in {403, 404}


def test_api_status_is_python() -> None:
    with _get("/api/v1/status") as response:
        assert response.status == 200
        payload = json.load(response)
        assert payload.get("runtime") == "python"


def test_realtime_ping_is_node() -> None:
    with _get("/realtime/ping") as response:
        assert response.status == 200
        payload = json.load(response)
        assert payload.get("runtime") == "node"


def test_realtime_websocket_switches_protocol() -> None:
    conn = http.client.HTTPSConnection("127.0.0.1", 18089, context=CTX, timeout=5)
    try:
        conn.putrequest("GET", "/realtime/ws", skip_host=False, skip_accept_encoding=True)
        conn.putheader("Upgrade", "websocket")
        conn.putheader("Connection", "Upgrade")
        conn.putheader("Sec-WebSocket-Key", "dGhlIHNhbXBsZSBub25jZQ==")
        conn.putheader("Sec-WebSocket-Version", "13")
        conn.endheaders()
        response = conn.getresponse()
        assert response.status == 101
    finally:
        conn.close()


def test_http_redirects_to_https() -> None:
    conn = http.client.HTTPConnection("127.0.0.1", 18090, timeout=5)
    try:
        conn.request("GET", "/health")
        response = conn.getresponse()
        assert response.status in {301, 302, 308}
        location = response.getheader("Location") or ""
        assert "https" in location.lower()
    finally:
        conn.close()


def test_security_headers_on_health() -> None:
    with _get("/health") as response:
        headers = {key.lower(): value for key, value in response.headers.items()}
        assert "strict-transport-security" in headers
        assert headers.get("x-content-type-options") == "nosniff"


def test_p95_latency_under_cap() -> None:
    samples: list[float] = []
    for _ in range(20):
        started = time.perf_counter()
        try:
            with _get("/health"):
                samples.append(time.perf_counter() - started)
        except (urllib.error.URLError, TimeoutError):
            samples.append(5.0)
    samples.sort()
    p95 = samples[max(int(len(samples) * 0.95) - 1, 0)]
    assert p95 < 1.0, f"p95 {p95:.3f}s exceeds 1.0s cap"
