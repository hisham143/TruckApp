import pytest
import json


class TestAuthEndpoints:
    def test_register_user(self, client):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "password": "testpass123",
                "role": "merchant",
                "tenant_id": "tenant-1"
            }
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert "access_token" in data

    def test_register_invalid_email(self, client):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "invalid-email",
                "password": "testpass123",
                "role": "merchant",
                "tenant_id": "tenant-1"
            }
        )
        # Should fail validation
        assert response.status_code in [400, 422]

    def test_login_success(self, client):
        # First register
        register_response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "login@example.com",
                "password": "testpass123",
                "role": "merchant",
                "tenant_id": "tenant-1"
            }
        )
        assert register_response.status_code in [200, 201]

        # Then login
        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "login@example.com",
                "password": "testpass123"
            }
        )
        assert login_response.status_code == 200
        data = login_response.json()
        assert "access_token" in data

    def test_login_wrong_password(self, client):
        # First register
        client.post(
            "/api/v1/auth/register",
            json={
                "email": "wrong@example.com",
                "password": "testpass123",
                "role": "merchant",
                "tenant_id": "tenant-1"
            }
        )

        # Try login with wrong password
        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "wrong@example.com",
                "password": "wrongpass"
            }
        )
        assert login_response.status_code in [400, 401]

    def test_login_nonexistent_user(self, client):
        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "password"
            }
        )
        assert login_response.status_code in [400, 401, 404]

    def test_protected_route_without_token(self, client):
        response = client.get("/api/v1/analytics/platform")
        assert response.status_code == 401

    def test_protected_route_with_valid_token(self, client, test_headers):
        response = client.get("/api/v1/analytics/platform", headers=test_headers)
        # Should succeed (or fail with proper data error, not auth error)
        assert response.status_code != 401

    def test_invalid_token(self, client):
        headers = {"Authorization": "Bearer invalid_token_here"}
        response = client.get("/api/v1/analytics/platform", headers=headers)
        assert response.status_code == 401
