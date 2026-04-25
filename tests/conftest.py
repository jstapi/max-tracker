"""
Shared fixtures for all test modules.
"""

import pytest
import requests
import uuid
from typing import Generator

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="session")
def base_url() -> str:
    """Return base URL of the API."""
    return BASE_URL


@pytest.fixture
def api_client(base_url: str) -> Generator:
    """
    Return a requests.Session with base URL.
    Yields session and closes after test.
    """
    session = requests.Session()
    session.base_url = base_url
    yield session
    session.close()


@pytest.fixture
def create_session(api_client, base_url):
    """
    Helper fixture to create a new session and return its ID.
    Also cleans up by ending the session after test (optional).
    """
    session_ids = []

    def _create(ip: str = "127.0.0.1", user_agent: str = None, referer: str = None):
        payload = {"ip": ip}
        if user_agent:
            payload["user_agent"] = user_agent
        if referer:
            payload["referer"] = referer
        resp = api_client.post(f"{base_url}/sessions/start", json=payload)
        assert resp.status_code == 200
        session_id = resp.json()["session_id"]
        session_ids.append(session_id)
        return session_id

    yield _create

    # Optional: end all created sessions after test
    for sid in session_ids:
        try:
            api_client.post(f"{base_url}/sessions/end", json={"session_id": sid})
        except Exception:
            pass

