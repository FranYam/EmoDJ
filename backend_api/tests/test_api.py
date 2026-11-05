"""Independent HTTP tests for the FastAPI layer (Phase 5).

These tests hit the app in-process with TestClient. They do not start a
real TCP server. The recommendation rules stay in the Python module;
here we only check status codes and JSON shape.
"""

from fastapi.testclient import TestClient

from backend_api.main import app

client = TestClient(app)

EXAMPLE = {
    "emotion": "sadness",
    "mode": "change_mood",
    "category": "rap",
    "limit": 5,
}


def test_health_returns_catalog_metadata():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["song_count"] == 60
    assert body["emotions"] == ["sadness", "joy", "love", "anger", "fear", "surprise"]
    assert body["categories"] == ["classic", "rap"]
    assert body["modes"] == ["stay_mood", "change_mood"]


def test_recommend_example_payload():
    response = client.post("/recommend", json=EXAMPLE)
    assert response.status_code == 200
    body = response.json()
    assert body["detected_emotion"] == "sadness"
    assert body["mode"] == "change_mood"
    assert body["category"] == "rap"
    assert body["target_emotions"] == ["joy"]
    assert body["count"] == 5
    assert len(body["recommendations"]) == 5
    for song in body["recommendations"]:
        assert set(song) == {"title", "artist", "youtube_url"}
        assert song["youtube_url"].startswith("https://www.youtube.com/")


def test_recommend_stay_mood_classic():
    response = client.post(
        "/recommend",
        json={"emotion": "fear", "mode": "stay_mood", "category": "classic"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["requested_limit"] == 5
    assert body["target_emotions"] == ["fear"]


def test_recommend_rejects_unknown_emotion():
    response = client.post(
        "/recommend",
        json={"emotion": "happy", "mode": "stay_mood", "category": "classic"},
    )
    assert response.status_code == 400
    assert "Unknown emotion" in response.json()["detail"]


def test_recommend_rejects_unknown_category():
    response = client.post(
        "/recommend",
        json={"emotion": "sadness", "mode": "stay_mood", "category": "jazz"},
    )
    assert response.status_code == 400
    assert "Unknown category" in response.json()["detail"]


def test_recommend_rejects_missing_field():
    response = client.post("/recommend", json={"emotion": "sadness"})
    assert response.status_code == 422


def test_recommend_normalizes_aliases():
    response = client.post(
        "/recommend",
        json={"emotion": "Joy", "mode": "change", "category": "Classic", "limit": 3},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["detected_emotion"] == "joy"
    assert body["mode"] == "change_mood"
    assert body["category"] == "classic"
    assert body["target_emotions"] == ["surprise"]
    assert body["count"] == 3


def test_cors_preflight_allows_browser_clients():
    response = client.options(
        "/recommend",
        headers={
            "Origin": "http://localhost:1234",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code in (200, 204)
    assert response.headers.get("access-control-allow-origin") == "*"


def test_analyze_requires_text():
    response = client.post(
        "/analyze-and-recommend",
        json={
            "mode": "stay_mood",
            "category": "classic",
        },
    )
    assert response.status_code == 422


def test_analyze_and_recommend():
    response = client.post(
        "/analyze-and-recommend",
        json={
            "text": "I feel overwhelmed and sad because of my exams.",
            "mode": "stay_mood",
            "category": "classic",
            "limit": 5,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["classifier"] == "bilstm"
    assert body["detected_emotion"] in [
        "sadness",
        "joy",
        "love",
        "anger",
        "fear",
        "surprise",
    ]
    assert 0.0 <= body["confidence"] <= 1.0
    assert set(body["probabilities"]) == {
        "sadness",
        "joy",
        "love",
        "anger",
        "fear",
        "surprise",
    }
    assert body["input_text"].startswith("I feel overwhelmed")
    assert body["count"] == 5
