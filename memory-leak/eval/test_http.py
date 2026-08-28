"""Hidden HTTP checks for memory-leak. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import urllib.request

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)

BODY = json.dumps({"blob": "y" * (200 * 1024)}).encode()


def _get(path: str, timeout: float = 10.0):
    request = urllib.request.Request(f"{BASE}{path}")
    return urllib.request.urlopen(request, timeout=timeout)


def _post(path: str, timeout: float = 10.0):
    request = urllib.request.Request(
        f"{BASE}{path}",
        data=BODY,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(request, timeout=timeout)


def test_track_then_health_and_items() -> None:
    for _ in range(200):
        with _post("/api/v1/track") as response:
            assert response.status == 200
    with _get("/health") as response:
        assert response.status == 200
    with _get("/api/v1/items") as response:
        assert response.status == 200
        payload = json.load(response)
        assert isinstance(payload, list)
        assert payload
