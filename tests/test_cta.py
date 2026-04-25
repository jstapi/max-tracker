import uuid


def test_cta_click_success(api_client, base_url, create_session):
    """POST /cta/click - valid session_id and event_type returns 200 with event_id."""
    session_id = create_session("5.6.7.8")
    payload = {
        "session_id": session_id,
        "event_type": "button_click",
        "event_data": {"button": "signup", "position": "hero"}
    }
    response = api_client.post(f"{base_url}/cta/click", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "event_id" in data
    assert data["status"] == "logged"


def test_cta_click_minimal(api_client, base_url, create_session):
    """POST /cta/click - only required fields (session_id, event_type)."""
    session_id = create_session("9.9.9.9")
    payload = {"session_id": session_id, "event_type": "download"}
    response = api_client.post(f"{base_url}/cta/click", json=payload)
    assert response.status_code == 200
    assert "event_id" in response.json()


def test_cta_click_missing_session_id(api_client, base_url):
    """POST /cta/click - missing session_id returns 422."""
    payload = {"event_type": "click"}
    response = api_client.post(f"{base_url}/cta/click", json=payload)
    assert response.status_code == 422


def test_cta_click_missing_event_type(api_client, base_url):
    """POST /cta/click - missing event_type returns 422."""
    payload = {"session_id": str(uuid.uuid4())}
    response = api_client.post(f"{base_url}/cta/click", json=payload)
    assert response.status_code == 422


def test_cta_click_with_nonexistent_session(api_client, base_url):
    """POST /cta/click - session_id that does not exist returns 404."""
    payload = {
        "session_id": str(uuid.uuid4()),
        "event_type": "click"
    }
    response = api_client.post(f"{base_url}/cta/click", json=payload)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()