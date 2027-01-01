from fastapi.testclient import TestClient
from app.main import app


def test_tiruppur_datasets_and_api():
    with TestClient(app) as client:
        # 1. Exact counts: 20 Traffic + 20 Utilities + 5 Safety = 45
        h = client.get("/api/v1/health")
        assert h.status_code == 200
        counts = h.json()["counts"]
        assert counts["traffic"] == 20
        assert counts["utilities"] == 20
        assert counts["public_safety"] == 5
        assert counts["total"] == 45

        # 2. Geographic hierarchy check (no local_body == "Tiruppur")
        traffic = client.get("/api/v1/traffic").json()
        assert len(traffic) == 20
        for r in traffic:
            assert r["district"] == "Tiruppur"
            assert r["local_body"] != "Tiruppur"
            assert r["road_name"]

        utilities = client.get("/api/v1/utilities").json()
        assert len(utilities) == 20
        levels = {u["consumption_level"] for u in utilities}
        assert {"HIGH", "NORMAL", "LOW"}.issubset(levels)

        safety = client.get("/api/v1/safety").json()
        assert len(safety) == 5

        # 3. Overview, Combined, Predictions, Alerts
        assert client.get("/api/v1/overview").status_code == 200
        assert client.get("/api/v1/combined").status_code == 200
        assert client.get("/api/v1/predictions").status_code == 200
        assert client.get("/api/v1/alerts").status_code == 200
