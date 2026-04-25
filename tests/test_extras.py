"""
Tests for extra endpoints: online count, user history, CTA summary.
"""

from datetime import datetime, timedelta


def test_online_count(api_client, base_url, create_session):
    """GET /extras/online-count - returns current online sessions count."""
    create_session("203.0.113.1")
    response = api_client.get(f"{base_url}/extras/online-count")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, (int, dict))


def test_user_history_valid_ip(api_client, base_url, create_session):
    """GET /extras/user-history/{ip} - returns history for given IP."""
    test_ip = "203.0.113.5"
    create_session(test_ip)
    response = api_client.get(f"{base_url}/extras/user-history/{test_ip}")
    assert response.status_code == 200
    assert response.json() is not None


def test_user_history_nonexistent_ip(api_client, base_url):
    """GET /extras/user-history/{ip} - IP with no data returns empty or 200."""
    response = api_client.get(f"{base_url}/extras/user-history/255.255.255.255")
    assert response.status_code == 200
    data = response.json()
    # Should be empty list or object
    assert data is not None


def test_cta_summary_without_dates(api_client, base_url):
    """GET /extras/cta-summary - returns summary for all time."""
    response = api_client.get(f"{base_url}/extras/cta-summary")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, (dict, list))


def test_cta_summary_with_date_range(api_client, base_url):
    """GET /extras/cta-summary - date range filtering."""
    start = (datetime.now() - timedelta(days=30)).date().isoformat()
    end = datetime.now().date().isoformat()
    params = {"start_date": start, "end_date": end}
    response = api_client.get(f"{base_url}/extras/cta-summary", params=params)
    assert response.status_code == 200


def test_cta_summary_invalid_date(api_client, base_url):
    """GET /extras/cta-summary - invalid date returns 422."""
    params = {"start_date": "invalid"}
    response = api_client.get(f"{base_url}/extras/cta-summary", params=params)
    assert response.status_code == 422