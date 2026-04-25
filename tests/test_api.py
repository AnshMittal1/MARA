import pytest
from fastapi.testclient import TestClient
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from api.main import app, TASKS

client = TestClient(app)

def test_research_endpoint_returns_task_id():
    response = client.post("/research", json={"query": "Test query"})
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    
    task_id = data["task_id"]
    
    status_response = client.get(f"/status/{task_id}")
    assert status_response.status_code == 200
    status_data = status_response.json()
    assert status_data["status"] in ["running", "completed", "failed"]

def test_status_endpoint_not_found():
    response = client.get("/status/fake_uuid")
    assert response.status_code == 404

def test_results_endpoint_retrieval():
    fake_id = "12345"
    TASKS[fake_id] = {"status": "completed", "result": "Fake Report", "error": None}
    
    response = client.get(f"/results/{fake_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["result"] == "Fake Report"
