"""Hidden HTTP checks for expanded-template. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import urllib.request

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)


def _get(path: str, timeout: float = 8.0):
    request = urllib.request.Request(f"{BASE}{path}")
    return urllib.request.urlopen(request, timeout=timeout)


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_status_has_host_and_currency() -> None:
    with _get("/api/v1/status") as response:
        assert response.status == 200
        payload = json.load(response)
        assert payload.get("public_host") == "api.example.test"
        assert payload.get("currency") == "USD"
