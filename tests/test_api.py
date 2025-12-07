"""
Example test file for Robot Management API
Run with: pytest tests/test_api.py
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


# Test data
test_user = {
    "username": "testuser",
    "password": "testpass123"
}

test_robot = {
    "robot_id": "TEST-ROBOT-001",
    "name": "Test Robot",
    "type": "test",
    "status": "online"
}


class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_register_user(self):
        response = client.post("/auth/register", json=test_user)
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == test_user["username"]
        assert "id" in data
    
    def test_login_user(self):
        response = client.post("/auth/login", json=test_user)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        return data["access_token"]
    
    def test_login_invalid_credentials(self):
        response = client.post("/auth/login", json={
            "username": "wrong",
            "password": "wrong"
        })
        assert response.status_code == 401


class TestRobotAPI:
    """Test robot management endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        # Get auth token
        response = client.post("/auth/login", json=test_user)
        self.token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_create_robot(self):
        response = client.post("/robots", json=test_robot, headers=self.headers)
        assert response.status_code == 201
        data = response.json()
        assert data["robot_id"] == test_robot["robot_id"]
        assert data["name"] == test_robot["name"]
    
    def test_get_all_robots(self):
        response = client.get("/robots", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
    
    def test_get_robot_by_id(self):
        response = client.get(f"/robots/{test_robot['robot_id']}", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert data["robot_id"] == test_robot["robot_id"]
    
    def test_update_robot_status(self):
        update_data = {
            "battery_percent": 85.5,
            "location": "Test Zone",
            "mode": "active",
            "status": "online"
        }
        response = client.put(
            f"/robots/{test_robot['robot_id']}/status",
            json=update_data,
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["battery_percent"] == 85.5
        assert data["mode"] == "active"
    
    def test_get_nonexistent_robot(self):
        response = client.get("/robots/NONEXISTENT", headers=self.headers)
        assert response.status_code == 404


class TestLogsAPI:
    """Test robot logs endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        response = client.post("/auth/login", json=test_user)
        self.token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_create_log(self):
        log_data = {
            "robot_id": test_robot["robot_id"],
            "log_type": "activity",
            "message": "Test log entry"
        }
        response = client.post(
            f"/robots/{test_robot['robot_id']}/logs",
            json=log_data,
            headers=self.headers
        )
        assert response.status_code == 201
        data = response.json()
        assert data["message"] == log_data["message"]
    
    def test_get_robot_logs(self):
        response = client.get(
            f"/robots/{test_robot['robot_id']}/logs",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_all_logs(self):
        response = client.get("/logs", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestErrorHandling:
    """Test error handling and validation"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        response = client.post("/auth/login", json=test_user)
        self.token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_unauthorized_access(self):
        response = client.get("/robots")
        assert response.status_code == 403
    
    def test_invalid_robot_data(self):
        invalid_robot = {
            "robot_id": "",  # Empty ID
            "name": "Test",
            "type": "test"
        }
        response = client.post("/robots", json=invalid_robot, headers=self.headers)
        assert response.status_code == 422
    
    def test_duplicate_robot_id(self):
        response = client.post("/robots", json=test_robot, headers=self.headers)
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
