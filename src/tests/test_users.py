from sqlalchemy.orm import Session

from models.user import User


class TestUserModel:
    """Test User database model directly."""

    def test_create_user_in_db(self, db_session: Session) -> None:
        """Test creating a user directly in the database."""
        user = User(email="dbtest@example.com", name="DB Test User")
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        assert user.id is not None
        assert user.email == "dbtest@example.com"
        assert user.name == "DB Test User"
        assert user.created_at is not None
