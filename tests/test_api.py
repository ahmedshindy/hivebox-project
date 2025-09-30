import os
from unittest.mock import patch
from hivebox.api import app, get_temperature_status
from hivebox import __version__


def test_version_endpoint():
    """Test /version endpoint returns correct version."""
    with app.test_client() as c:
        res = c.get("/version")
        assert res.status_code == 200
        assert res.get_json() == {"version": __version__}


def test_metrics_endpoint():
    """Test /metrics endpoint returns Prometheus metrics."""
    with app.test_client() as c:
        res = c.get("/metrics")
        assert res.status_code == 200
        assert "text/plain" in res.content_type
        content = res.get_data(as_text=True)
        assert "hivebox_requests_total" in content
        assert "hivebox_request_duration_seconds" in content


def test_temperature_status_function():
    """Test temperature status function with different ranges."""
    assert get_temperature_status(5.0) == "Too Cold"
    assert get_temperature_status(9.9) == "Too Cold"
    assert get_temperature_status(10.0) == "Good"
    assert get_temperature_status(20.0) == "Good"
    assert get_temperature_status(36.0) == "Good"
    assert get_temperature_status(37.0) == "Too Hot"
    assert get_temperature_status(50.0) == "Too Hot"


def test_temperature_endpoint_success(monkeypatch):
    """Test /temperature endpoint with successful data and status."""
    # Mock senseBox data with temperature sensors
    mock_box_data = {
        "sensors": [
            {
                "title": "Temperature",
                "unit": "°C",
                "lastMeasurement": {
                    "value": "20.5",
                    "createdAt": "2099-01-01T00:30:00Z"
                }
            }
        ]
    }
    
    mock_box_data2 = {
        "sensors": [
            {
                "title": "Temperature",
                "unit": "°C", 
                "lastMeasurement": {
                    "value": "22.0",
                    "createdAt": "2099-01-01T00:40:00Z"
                }
            }
        ]
    }

    class MockResponse:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json_data = json_data
            
        def json(self):
            return self._json_data

    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
            
        def __enter__(self):
            return self
            
        def __exit__(self, *args):
            return False
            
        def get(self, url, *args, **kwargs):
            if "5eba5fbad46fb8001b799786" in url:
                return MockResponse(200, mock_box_data)
            elif "5c21ff8f919bf8001adf2488" in url:
                return MockResponse(200, mock_box_data2)
            else:
                return MockResponse(404, {})

    import hivebox.api as api_mod
    monkeypatch.setattr(api_mod.httpx, "Client", MockClient)

    with app.test_client() as c:
        res = c.get("/temperature")
        assert res.status_code == 200
        body = res.get_json()
        assert "average_temperature_c" in body
        assert "status" in body
        assert "boxes_considered" in body
        assert body["average_temperature_c"] == 21.25  # (20.5 + 22.0) / 2
        assert body["status"] == "Good"  # 21.25 is in Good range
        assert body["boxes_considered"] == 2


def test_temperature_endpoint_too_cold(monkeypatch):
    """Test /temperature endpoint with cold temperature."""
    mock_box_data = {
        "sensors": [
            {
                "title": "Temperature",
                "unit": "°C",
                "lastMeasurement": {
                    "value": "5.0",
                    "createdAt": "2099-01-01T00:30:00Z"
                }
            }
        ]
    }

    class MockResponse:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json_data = json_data
            
        def json(self):
            return self._json_data

    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
            
        def __enter__(self):
            return self
            
        def __exit__(self, *args):
            return False
            
        def get(self, url, *args, **kwargs):
            return MockResponse(200, mock_box_data)

    import hivebox.api as api_mod
    monkeypatch.setattr(api_mod.httpx, "Client", MockClient)

    with app.test_client() as c:
        res = c.get("/temperature")
        assert res.status_code == 200
        body = res.get_json()
        assert body["average_temperature_c"] == 5.0
        assert body["status"] == "Too Cold"


def test_temperature_endpoint_too_hot(monkeypatch):
    """Test /temperature endpoint with hot temperature."""
    mock_box_data = {
        "sensors": [
            {
                "title": "Temperature",
                "unit": "°C",
                "lastMeasurement": {
                    "value": "40.0",
                    "createdAt": "2099-01-01T00:30:00Z"
                }
            }
        ]
    }

    class MockResponse:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json_data = json_data
            
        def json(self):
            return self._json_data

    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
            
        def __enter__(self):
            return self
            
        def __exit__(self, *args):
            return False
            
        def get(self, url, *args, **kwargs):
            return MockResponse(200, mock_box_data)

    import hivebox.api as api_mod
    monkeypatch.setattr(api_mod.httpx, "Client", MockClient)

    with app.test_client() as c:
        res = c.get("/temperature")
        assert res.status_code == 200
        body = res.get_json()
        assert body["average_temperature_c"] == 40.0
        assert body["status"] == "Too Hot"


def test_temperature_endpoint_no_data(monkeypatch):
    """Test /temperature endpoint when no temperature data is available."""
    mock_box_data = {
        "sensors": [
            {
                "title": "Humidity",
                "unit": "%",
                "lastMeasurement": {
                    "value": "60.0",
                    "createdAt": "2099-01-01T00:30:00Z"
                }
            }
        ]
    }

    class MockResponse:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json_data = json_data
            
        def json(self):
            return self._json_data

    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
            
        def __enter__(self):
            return self
            
        def __exit__(self, *args):
            return False
            
        def get(self, url, *args, **kwargs):
            return MockResponse(200, mock_box_data)

    import hivebox.api as api_mod
    monkeypatch.setattr(api_mod.httpx, "Client", MockClient)

    with app.test_client() as c:
        res = c.get("/temperature")
        assert res.status_code == 404
        body = res.get_json()
        assert "error" in body
        assert "No temperature values" in body["error"]


def test_temperature_endpoint_old_data(monkeypatch):
    """Test /temperature endpoint when data is older than 1 hour."""
    mock_box_data = {
        "sensors": [
            {
                "title": "Temperature",
                "unit": "°C",
                "lastMeasurement": {
                    "value": "20.0",
                    "createdAt": "2020-01-01T00:00:00Z"  # Very old data
                }
            }
        ]
    }

    class MockResponse:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json_data = json_data
            
        def json(self):
            return self._json_data

    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
            
        def __enter__(self):
            return self
            
        def __exit__(self, *args):
            return False
            
        def get(self, url, *args, **kwargs):
            return MockResponse(200, mock_box_data)

    import hivebox.api as api_mod
    monkeypatch.setattr(api_mod.httpx, "Client", MockClient)

    with app.test_client() as c:
        res = c.get("/temperature")
        assert res.status_code == 404
        body = res.get_json()
        assert "error" in body
        assert "No temperature values" in body["error"]


def test_temperature_endpoint_http_error(monkeypatch):
    """Test /temperature endpoint when HTTP request fails."""
    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
            
        def __enter__(self):
            return self
            
        def __exit__(self, *args):
            return False
            
        def get(self, url, *args, **kwargs):
            import httpx
            raise httpx.HTTPError("Connection failed")

    import hivebox.api as api_mod
    monkeypatch.setattr(api_mod.httpx, "Client", MockClient)

    with app.test_client() as c:
        res = c.get("/temperature")
        assert res.status_code == 502
        body = res.get_json()
        assert "error" in body
        assert "Failed to query openSenseMap" in body["error"]


def test_temperature_endpoint_custom_box_ids(monkeypatch):
    """Test /temperature endpoint with custom box IDs from environment."""
    mock_box_data = {
        "sensors": [
            {
                "title": "Temperature",
                "unit": "°C",
                "lastMeasurement": {
                    "value": "25.0",
                    "createdAt": "2099-01-01T00:30:00Z"
                }
            }
        ]
    }

    class MockResponse:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json_data = json_data
            
        def json(self):
            return self._json_data

    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
            
        def __enter__(self):
            return self
            
        def __exit__(self, *args):
            return False
            
        def get(self, url, *args, **kwargs):
            return MockResponse(200, mock_box_data)

    import hivebox.api as api_mod
    monkeypatch.setattr(api_mod.httpx, "Client", MockClient)

    # Set custom box IDs via environment variable
    with patch.dict(os.environ, {'HIVEBOX_SENSEBOX_IDS': 'custom1,custom2'}):
        with app.test_client() as c:
            res = c.get("/temperature")
            assert res.status_code == 200
            body = res.get_json()
            assert body["average_temperature_c"] == 25.0
            assert body["status"] == "Good"
            assert body["boxes_considered"] == 2  # Two custom boxes


