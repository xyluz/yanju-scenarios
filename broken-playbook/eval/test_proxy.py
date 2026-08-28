"""Hidden HTTP checks for broken-playbook. Not copied into the candidate workspace."""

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


def _get(path: str, timeout: float = 5.0):
    request = urllib.request.Request(f"{BASE}{path}")
    return urllib.request.urlopen(request, timeout=timeout)


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_api_items_returns_json_list() -> None:
    with _get("/api/items") as response:
        assert response.status == 200
        payload = json.load(response)
        assert isinstance(payload, list)
        assert payload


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
