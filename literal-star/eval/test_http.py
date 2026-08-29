"""Hidden HTTP checks for literal-star. Not copied into the candidate workspace."""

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


def test_orders_returns_json_list() -> None:
    with _get("/api/v1/orders") as response:
        assert response.status == 200
        payload = json.load(response)
        assert isinstance(payload, list)
        assert len(payload) >= 2
        for item in payload:
            assert "id" in item
            assert "name" in item
