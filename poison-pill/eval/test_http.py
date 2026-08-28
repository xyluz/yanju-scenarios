"""Hidden HTTP checks for poison-pill. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import time
import uuid
import urllib.request

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)


def _get(path: str, timeout: float = 5.0):
    request = urllib.request.Request(f"{BASE}{path}")
    return urllib.request.urlopen(request, timeout=timeout)


def _post(path: str, payload: dict, timeout: float = 5.0):
    data = json.dumps(payload).encode()
    request = urllib.request.Request(
        f"{BASE}{path}",
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(request, timeout=timeout)


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_register_produces_welcome() -> None:
    email = f"eval-{uuid.uuid4().hex}@yanju.dev"
    with _post("/api/v1/register", {"email": email}) as response:
        assert response.status == 202
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        with _get(f"/api/v1/notifications?email={email}") as response:
            assert response.status == 200
            payload = json.load(response)
            if payload:
                assert any(item.get("email") == email for item in payload)
                return
        time.sleep(1)
    raise AssertionError("welcome notification did not arrive")
