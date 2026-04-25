"""
Tests for statistics endpoints: visits and CTA events.
"""

from datetime import datetime, timedelta


def test_visits_stats_default_params(api_client, base_url):
    """GET /stats/visits - default parameters returns 200 with data."""
    response = api_client.get(f"{base_url}/stats/visits")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"


def test_visits_stats_with_filters(api_client, base_url):
    """GET /stats/visits - query parameters filtering and pagination."""
    today = datetime.now().date()
    start = (today - timedelta(days=7)).isoformat()
    end = today.isoformat()

    params = {
        "start_date": start,
        "end_date": end,
        "ip": "127.0.0.1",
        "sort_by": "start_time",
        "order": "asc",
        "limit": 10,
        "offset": 0
    }
    response = api_client.get(f"{base_url}/stats/visits", params=params)
    assert response.status_code == 200


def test_visits_stats_invalid_date_format(api_client, base_url):
    """GET /stats/visits - invalid date string returns 422."""
    params = {"start_date": "not-a-date"}
    response = api_client.get(f"{base_url}/stats/visits", params=params)
    assert response.status_code == 422


def test_visits_stats_large_limit(api_client, base_url):
    """GET /stats/visits - large limit should not crash."""
    response = api_client.get(f"{base_url}/stats/visits", params={"limit": 10000})
    assert response.status_code == 200


def test_visits_stats_invalid_sort_by(api_client, base_url):
    """GET /stats/visits - invalid sort_by may be ignored or return 422."""
    response = api_client.get(f"{base_url}/stats/visits", params={"sort_by": "invalid_column"})
    assert response.status_code in (200, 422)


def test_cta_stats_default_params(api_client, base_url):
    """GET /stats/cta - returns CTA events with default sorting."""
    response = api_client.get(f"{base_url}/stats/cta")
    assert response.status_code == 200


def test_cta_stats_filter_by_event_type(api_client, base_url):
    """GET /stats/cta - filter by event_type."""
    params = {"event_type": "button_click", "limit": 5}
    response = api_client.get(f"{base_url}/stats/cta", params=params)
    assert response.status_code == 200


def test_cta_stats_pagination(api_client, base_url):
    """GET /stats/cta - limit and offset work."""
    params = {"limit": 2, "offset": 0}
    response = api_client.get(f"{base_url}/stats/cta", params=params)
    assert response.status_code == 200