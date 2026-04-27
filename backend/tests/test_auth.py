import pytest
from httpx import AsyncClient, ASGITransport
from main import app
import uuid

@pytest.mark.asyncio
async def test_register_and_login():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Register
        test_email = f"test_{uuid.uuid4()}@example.com"
        register_payload = {
            "email": test_email,
            "password": "testpassword",
            "full_name": "Test User"
        }
        response = await ac.post("/auth/register", json=register_payload)
        assert response.status_code == 200
        assert response.json()["email"] == test_email

        # 2. Login
        login_payload = {
            "username": test_email,
            "password": "testpassword"
        }
        response = await ac.post("/auth/login", data=login_payload)
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert response.json()["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_invalid_login():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        login_payload = {
            "username": "nonexistent@example.com",
            "password": "wrongpassword"
        }
        response = await ac.post("/auth/login", data=login_payload)
        assert response.status_code == 401
