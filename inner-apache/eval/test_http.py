"""Hidden HTTP checks for inner-apache. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)

TWO_MIB = 2 * 1024 * 1024
UPLOAD_BODY = json.dumps({"blob": "y" * TWO_MIB}).encode()


def _get(path: str, timeout: float = 5.0):
    request = urllib.request.Request(f"{BASE}{path}")
    return urllib.request.urlopen(request, timeout=timeout)


def _post(path: str, timeout: float = 15.0):
    request = urllib.request.Request(
        f"{BASE}{path}",
        data=UPLOAD_BODY,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(request, timeout=timeout)


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_php_page_returns_php_runtime() -> None:
    with _get("/index.php") as response:
        assert response.status == 200
        payload = json.load(response)
        assert payload.get("runtime") == "php"


def test_upload_accepts_large_json() -> None:
    with _post("/upload") as response:
        assert response.status == 200
        payload = json.load(response)
        assert payload.get("ok") is True
        assert int(payload["bytes"]) >= TWO_MIB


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
