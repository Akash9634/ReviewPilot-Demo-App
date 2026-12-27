import os
from pathlib import Path

import httpx
import pytest
from dotenv import dotenv_values


@pytest.fixture(scope="session")
def demo_credentials() -> dict[str, str]:
    root = Path(__file__).resolve().parents[1]
    settings = dotenv_values(root / ".env")
    username = os.getenv("DEMO_USERNAME") or settings.get("DEMO_USERNAME")
    password = os.getenv("DEMO_PASSWORD") or settings.get("DEMO_PASSWORD")
    if not username or not password:
        pytest.fail("Set DEMO_USERNAME and DEMO_PASSWORD in the demo environment or root .env.")
    return {"username": username, "password": password}


@pytest.fixture
def api_client():
    url = os.getenv("DEMO_API_URL", "http://127.0.0.1:8001")
    with httpx.Client(base_url=url, timeout=5.0, trust_env=False) as client:
        yield client


@pytest.fixture
def auth_headers(api_client, demo_credentials) -> dict[str, str]:
    response = api_client.post("/api/auth/login", json=demo_credentials)
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}
