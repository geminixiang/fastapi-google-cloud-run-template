import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from db_models import User


class TestUserEndpoints:
    """Test user CRUD endpoints with PostgreSQL testcontainers."""

    def test_create_user(self, client: TestClient):
        """Test creating a new user."""
        response = client.post(
            "/users/",
            json={"email": "test@example.com", "name": "Test User"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["name"] == "Test User"
        assert "id" in data
        assert "created_at" in data

    def test_create_user_duplicate_email(self, client: TestClient):
        """Test creating a user with duplicate email fails."""
        # Create first user
        client.post(
            "/users/",
            json={"email": "duplicate@example.com", "name": "User One"}
        )

        # Try to create second user with same email
        response = client.post(
            "/users/",
            json={"email": "duplicate@example.com", "name": "User Two"}
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    def test_create_user_invalid_email(self, client: TestClient):
        """Test creating a user with invalid email fails."""
        response = client.post(
            "/users/",
            json={"email": "not-an-email", "name": "Test User"}
        )
        assert response.status_code == 422

    def test_get_user(self, client: TestClient):
        """Test getting a user by ID."""
        # Create a user first
        create_response = client.post(
            "/users/",
            json={"email": "getuser@example.com", "name": "Get User"}
        )
        user_id = create_response.json()["id"]

        # Get the user
        response = client.get(f"/users/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id
        assert data["email"] == "getuser@example.com"
        assert data["name"] == "Get User"

    def test_get_user_not_found(self, client: TestClient):
        """Test getting a non-existent user returns 404."""
        response = client.get("/users/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_list_users(self, client: TestClient):
        """Test listing all users."""
        # Create multiple users
        client.post("/users/", json={"email": "user1@example.com", "name": "User 1"})
        client.post("/users/", json={"email": "user2@example.com", "name": "User 2"})
        client.post("/users/", json={"email": "user3@example.com", "name": "User 3"})

        # List users
        response = client.get("/users/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3

    def test_list_users_with_pagination(self, client: TestClient):
        """Test listing users with pagination."""
        # Create users
        for i in range(5):
            client.post(
                "/users/",
                json={"email": f"page{i}@example.com", "name": f"Page User {i}"}
            )

        # Test with limit
        response = client.get("/users/?limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 2

        # Test with skip
        response = client.get("/users/?skip=2&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 2

    def test_delete_user(self, client: TestClient):
        """Test deleting a user."""
        # Create a user
        create_response = client.post(
            "/users/",
            json={"email": "deleteuser@example.com", "name": "Delete User"}
        )
        user_id = create_response.json()["id"]

        # Delete the user
        response = client.delete(f"/users/{user_id}")
        assert response.status_code == 204

        # Verify user is deleted
        get_response = client.get(f"/users/{user_id}")
        assert get_response.status_code == 404

    def test_delete_user_not_found(self, client: TestClient):
        """Test deleting a non-existent user returns 404."""
        response = client.delete("/users/99999")
        assert response.status_code == 404


class TestUserModel:
    """Test User database model directly."""

    def test_create_user_in_db(self, db_session: Session):
        """Test creating a user directly in the database."""
        user = User(email="dbtest@example.com", name="DB Test User")
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        assert user.id is not None
        assert user.email == "dbtest@example.com"
        assert user.name == "DB Test User"
        assert user.created_at is not None

    def test_user_unique_email_constraint(self, db_session: Session):
        """Test that email uniqueness is enforced at database level."""
        from sqlalchemy.exc import IntegrityError

        user1 = User(email="unique@example.com", name="User 1")
        db_session.add(user1)
        db_session.commit()

        user2 = User(email="unique@example.com", name="User 2")
        db_session.add(user2)

        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_query_user_by_email(self, db_session: Session):
        """Test querying users by email."""
        user = User(email="querytest@example.com", name="Query Test")
        db_session.add(user)
        db_session.commit()

        queried_user = db_session.query(User).filter(
            User.email == "querytest@example.com"
        ).first()

        assert queried_user is not None
        assert queried_user.email == "querytest@example.com"
        assert queried_user.name == "Query Test"

    def test_user_repr(self, db_session: Session):
        """Test User model __repr__ method."""
        user = User(email="repr@example.com", name="Repr User")
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        repr_str = repr(user)
        assert "User" in repr_str
        assert str(user.id) in repr_str
        assert "repr@example.com" in repr_str
