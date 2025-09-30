from hivebox.api import app
from hivebox import __version__


def test_version_endpoint():
    with app.test_client() as c:
        res = c.get("/version")
        assert res.status_code == 200
        assert res.get_json() == {"version": __version__}


def test_temperature_endpoint_average(monkeypatch):
    sample = [
        {"value": "20.0", "createdAt": "2099-01-01T00:30:00Z"},
        {"value": "22.0", "createdAt": "2099-01-01T00:40:00Z"},
    ]

    class DummyResp:
        def raise_for_status(self):
            return None

        def json(self):
            return sample

    class DummyClient:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, *args, **kwargs):
            return DummyResp()

    import hivebox.api as api_mod

    monkeypatch.setattr(api_mod.httpx, "Client", DummyClient)

    with app.test_client() as c:
        res = c.get("/temperature")
        assert res.status_code == 200
        body = res.get_json()
        assert set(body.keys()) == {"average_temperature_c"}
        assert body["average_temperature_c"] == 21.0


