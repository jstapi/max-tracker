import uuid
import pytest


def test_start_session_success(api_client, base_url):
    """POST /sessions/start - valid request returns session_id."""
    payload = {
        "ip": "192.168.1.100",
        "user_agent": "Mozilla/5.0 (Test)",
        "referer": "https://example.com"
    }
    response = api_client.post(f"{base_url}/sessions/start", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    # Validate UUID format
    try:
        uuid.UUID(data["session_id"])
    except ValueError:
        pytest.fail("session_id is not a valid UUID")


def test_start_session_minimal_payload(api_client, base_url):
    """POST /sessions/start - only required field 'ip'."""
    payload = {"ip": "10.0.0.1"}
    response = api_client.post(f"{base_url}/sessions/start", json=payload)
    assert response.status_code == 200
    assert "session_id" in response.json()


def test_start_session_missing_ip(api_client, base_url):
    """POST /sessions/start - missing required field 'ip' returns 422."""
    payload = {"user_agent": "test"}
    response = api_client.post(f"{base_url}/sessions/start", json=payload)
    assert response.status_code == 422
    error_data = response.json()
    assert "detail" in error_data
    errors = error_data["detail"]
    assert any("ip" in str(err["loc"]) for err in errors)


def test_end_session_success(api_client, base_url, create_session):
    """POST /sessions/end - valid session_id returns 200 with status."""
    session_id = create_session("1.2.3.4")
    payload = {"session_id": session_id}
    response = api_client.post(f"{base_url}/sessions/end", json=payload)
    assert response.status_code == 200
    assert response.json() == {"status": "ended"}


def test_end_session_invalid_uuid(api_client, base_url):
    """POST /sessions/end - invalid session_id format returns 422."""
    payload = {"session_id": "not-a-uuid"}
    response = api_client.post(f"{base_url}/sessions/end", json=payload)
    assert response.status_code == 422


def test_end_session_missing_session_id(api_client, base_url):
    """POST /sessions/end - missing session_id returns 422."""
    response = api_client.post(f"{base_url}/sessions/end", json={})
    assert response.status_code == 422


def test_end_session_nonexistent_session(api_client, base_url):
    """POST /sessions/end - nonexistent session_id returns 404."""
    fake_id = str(uuid.uuid4())
    payload = {"session_id": fake_id}
    response = api_client.post(f"{base_url}/sessions/end", json=payload)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()