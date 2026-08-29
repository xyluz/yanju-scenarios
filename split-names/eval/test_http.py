"""Hidden HTTP checks for split-names. Not copied into the candidate workspace."""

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


def _post_file(filename: str, timeout: float = 8.0):
    boundary = "----yanju"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: application/octet-stream\r\n\r\n"
        f"hello\r\n"
        f"--{boundary}--\r\n"
    ).encode()
    request = urllib.request.Request(
        f"{BASE}/api/v1/uploads",
        data=body,
        method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    return urllib.request.urlopen(request, timeout=timeout)


def test_health_returns_200() -> None:
    with _get("/health") as response:
        assert response.status == 200


def test_seeded_spaced_name_is_listed() -> None:
    with _get("/api/v1/uploads") as response:
        assert response.status == 200
        payload = json.load(response)
        assert isinstance(payload, list)
        assert "hello.txt" in payload
        assert "my file.pdf" in payload


def test_post_spaced_name_is_listed() -> None:
    with _post_file("second doc.txt") as response:
        assert response.status == 200
    with _get("/api/v1/uploads") as response:
        payload = json.load(response)
        assert "second doc.txt" in payload
