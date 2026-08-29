"""Hidden HTTP checks for uneven-pool. Not copied into the candidate workspace."""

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


def _work_once() -> tuple[int | None, str | None]:
    try:
        with _get("/api/v1/work") as response:
            payload = json.load(response)
            return response.status, str(payload.get("instance") or "")
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None, None


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_work_pool_is_weighted_and_unhealthy_member_drops() -> None:
    for _ in range(20):
        _work_once()

    statuses: list[int | None] = []
    instances: list[str] = []
    for _ in range(120):
        status, instance = _work_once()
        statuses.append(status)
        if status == 200 and instance:
            instances.append(instance)

    failures = sum(1 for status in statuses if status != 200)
    assert failures / len(statuses) < 0.15, f"5xx rate {failures}/{len(statuses)}"

    a = instances.count("a")
    b = instances.count("b")
    c = instances.count("c")
    assert a + b >= 40, f"not enough 200s: a={a} b={b} c={c}"
    share = a / (a + b)
    assert 0.60 <= share <= 0.90, f"a/(a+b)={share:.3f} a={a} b={b}"
    assert c <= 2, f"instance c still in pool: {c}"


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
