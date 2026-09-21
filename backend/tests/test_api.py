from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_current_season():
    response = client.get("/api/season/current")
    assert response.status_code == 200
    data = response.json()
    assert "year" in data
    assert "season" in data
    assert data["season"] in ["winter", "spring", "summer", "fall"]


def test_seasonal_schedule_endpoint():
    response = client.get("/api/schedule/seasonal?year=2026&season=winter&timezone=America/Chicago")
    assert response.status_code == 200
    data = response.json()
    assert data["year"] == 2026
    assert data["season"] == "winter"
    assert "schedule" in data
    assert "daily_max_cols" in data
    assert isinstance(data["schedule"]["Monday"], list)
