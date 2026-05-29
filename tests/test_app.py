from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_query_endpoint():
    response = client.post("/query", json={"question": "How many students enrolled in python courses in 2024?"})
    assert response.status_code == 200
    data = response.json()
    assert "sql" in data
    assert "result" in data
    assert "execution_time" in data
    
    # SQLite returns the COUNT as student_count
    assert isinstance(data["result"], list)

def test_query_endpoint_invalid_question():
    response = client.post("/query", json={"question": "Delete all users"})
    assert response.status_code == 400
    assert "Unsupported question" in response.json()["detail"]

def test_stats_endpoint():
    # Trigger a query first to ensure stats exist
    client.post("/query", json={"question": "List courses in category AI"})
    
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_queries" in data
    assert "common_keywords" in data
    assert "slowest_query" in data
    assert data["total_queries"] > 0