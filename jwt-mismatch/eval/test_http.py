"""Hidden HTTP checks for jwt-mismatch. Not copied into the candidate workspace."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

import pytest

BASE = os.environ.get("YANJU_BASE_URL")
if not BASE:
    pytest.skip("YANJU_BASE_URL is not set", allow_module_level=True)


def _open(path: str, data: bytes | None = None, headers: dict | None = None, timeout: float = 5.0):
    request = urllib.request.Request(
        f"{BASE}{path}",
        data=data,
        headers=headers or {},
        method="POST" if data is not None else "GET",
    )
    return urllib.request.urlopen(request, timeout=timeout)


def test_health_returns_200() -> None:
    with _open("/health") as response:
        assert response.status == 200


def test_login_then_me() -> None:
    body = json.dumps({"email": "demo@yanju.dev", "password": "demo"}).encode()
    with _open("/auth/login", data=body, headers={"Content-Type": "application/json"}) as response:
        assert response.status == 200
        payload = json.load(response)
        token = payload["token"]
        assert token

    with pytest.raises(urllib.error.HTTPError) as missing:
        _open("/api/v1/me")
    assert missing.value.code == 401

    with _open("/api/v1/me", headers={"Authorization": f"Bearer {token}"}) as response:
        assert response.status == 200
        me = json.load(response)
        assert me["email"] == "demo@yanju.dev"
