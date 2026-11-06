import json
import time
import pytest
from app import app
from config import Config

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_chat_api(client):
    response = client.post("/api/chat", json={
        "message": "How much is the BCA fee?",
        "language": "en"
    })
    assert response.status_code == 200
    data = response.get_json()
    assert "reply" in data
    assert "65,000" in data["reply"]
    assert data["intent"] == "fees"

def test_feedback_api(client):
    # First send chat to get log id
    chat_res = client.post("/api/chat", json={"message": "hello"})
    chat_log_id = chat_res.get_json()["chat_log_id"]

    # Post feedback
    fb_res = client.post("/api/feedback", json={
        "chat_log_id": chat_log_id,
        "rating": 1
    })
    assert fb_res.status_code == 200
    assert fb_res.get_json()["status"] == "success"

def test_admin_auth_flow(client):
    # 1. Unauthenticated access to admin endpoints should be rejected
    res = client.get("/admin/analytics")
    assert res.status_code in (401, 302)

    # 2. Login with wrong password
    bad_login = client.post("/admin/login", json={"username": "admin", "password": "wrongpassword"})
    assert bad_login.status_code == 401

    # 3. Successful login
    good_login = client.post("/admin/login", json={
        "username": Config.DEFAULT_ADMIN_USER,
        "password": Config.DEFAULT_ADMIN_PASS
    })
    assert good_login.status_code == 200

    # 4. Now analytics should succeed
    analytics_res = client.get("/admin/analytics")
    assert analytics_res.status_code == 200
    data = analytics_res.get_json()
    assert "total_chats" in data
    assert "fallback_rate" in data

def test_export_csv(client):
    # Login first
    client.post("/admin/login", json={
        "username": Config.DEFAULT_ADMIN_USER,
        "password": Config.DEFAULT_ADMIN_PASS
    })
    res = client.get("/admin/export_csv")
    assert res.status_code == 200
    assert res.headers["Content-Type"].startswith("text/csv")
    assert b"Log ID,Session ID,User Message" in res.data

def test_sql_injection_resilience(client):
    sql_payloads = [
        "' OR '1'='1",
        "'; DROP TABLE chat_logs; --",
        "UNION SELECT username, password_hash FROM admins--"
    ]
    for payload in sql_payloads:
        res = client.post("/api/chat", json={"message": payload})
        assert res.status_code == 200 # App handles gracefully without SQL error

def test_response_time_performance(client):
    """SRS Requirement: Average response time under 2 seconds."""
    times = []
    for _ in range(10):
        t0 = time.time()
        res = client.post("/api/chat", json={"message": "tell me about BCA fees"})
        t1 = time.time()
        assert res.status_code == 200
        times.append(t1 - t0)

    avg_time = sum(times) / len(times)
    print(f"\nAverage Response Time: {avg_time:.4f}s")
    assert avg_time < 2.0, f"Average response time {avg_time}s exceeded 2 seconds"
