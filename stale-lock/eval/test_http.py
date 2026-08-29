"""Hidden HTTP checks for stale-lock. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import time
import urllib.request
import uuid

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)


def _get(path: str, timeout: float = 8.0):
    request = urllib.request.Request(f"{BASE}{path}")
    return urllib.request.urlopen(request, timeout=timeout)


def _post(path: str, payload: dict, timeout: float = 8.0):
    body = json.dumps(payload).encode()
    request = urllib.request.Request(
        f"{BASE}{path}",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(request, timeout=timeout)


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_job_completes() -> None:
    job_id = f"eval-{uuid.uuid4()}"
    with _post("/api/v1/jobs", {"id": job_id}) as response:
        assert response.status == 202
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        with _get(f"/api/v1/jobs?id={job_id}") as response:
            assert response.status == 200
            payload = json.load(response)
            if payload.get("ok") is True:
                return
        time.sleep(0.5)
    raise AssertionError("job did not finish within 30s")
