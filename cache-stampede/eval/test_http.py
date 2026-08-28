"""Hidden HTTP checks for cache-stampede. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)


def _get(path: str, timeout: float = 5.0) -> tuple[int, float]:
    started = time.perf_counter()
    request = urllib.request.Request(f"{BASE}{path}")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.load(response)
            elapsed = time.perf_counter() - started
            assert response.status == 200
            assert isinstance(payload, list)
            assert payload
            return response.status, elapsed
    except (urllib.error.URLError, TimeoutError):
        return 0, 5.0


def _burst_p95() -> float:
    samples: list[float] = []
    with ThreadPoolExecutor(max_workers=15) as pool:
        futs = [pool.submit(_get, "/api/v1/catalog") for _ in range(15)]
        for fut in as_completed(futs):
            _status, elapsed = fut.result()
            samples.append(elapsed)
    samples.sort()
    return samples[max(int(len(samples) * 0.95) - 1, 0)]


def test_catalog_stays_fast_across_expiry_window() -> None:
    deadline = time.monotonic() + 70
    while time.monotonic() < deadline:
        p95 = _burst_p95()
        assert p95 < 2.5, f"p95 {p95:.3f}s exceeds 2.5s cap"
        time.sleep(5)
