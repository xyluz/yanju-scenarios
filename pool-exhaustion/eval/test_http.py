"""Hidden HTTP checks for pool-exhaustion. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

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


def test_concurrent_items_all_200() -> None:
    def one() -> int:
        with _get("/api/v1/items") as response:
            payload = json.load(response)
            assert isinstance(payload, list)
            assert payload
            return response.status

    with ThreadPoolExecutor(max_workers=25) as pool:
        futs = [pool.submit(one) for _ in range(25)]
        codes = [fut.result() for fut in as_completed(futs)]
    assert codes == [200] * 25
