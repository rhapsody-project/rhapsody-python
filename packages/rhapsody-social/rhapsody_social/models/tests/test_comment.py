"""Tests for Comment model mixin."""

import uuid
from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from rhapsody_social.models.comment import CommentMixin

Base = declarative_base()


class TestComment(CommentMixin, Base):
    """Test implementation of CommentMixin."""

    __tablename__ = "test_comments"


@pytest.fixture(scope="function")
def db_engine():
    """Create an in-memory SQLite engine for testing."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create a test database session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


class TestCommentMixin:
    """Tests for CommentMixin."""

    def test_create_comment(self, db_session):
        """Test creating a comment with mixin."""
        user_id = uuid.uuid4()
        parent_id = uuid.uuid4()
        comment = TestComment(
            text="This is a comment",
            user_id=user_id,
            parent_id=parent_id,
            parent_type="activity",
        )
        db_session.add(comment)
        db_session.commit()

        assert comment.id is not None
        assert comment.text == "This is a comment"
        assert comment.user_id == user_id
        assert comment.parent_id == parent_id
        assert comment.parent_type == "activity"

    def test_comment_default_values(self, db_session):
        """Test comment default values."""
        user_id = uuid.uuid4()
        parent_id = uuid.uuid4()
        comment = TestComment(
            text="Test",
            user_id=user_id,
            parent_id=parent_id,
            parent_type="activity",
        )
        db_session.add(comment)
        db_session.commit()

        assert comment.endorsement_count == 0
        assert comment.created is not None

    def test_increment_endorsement_count(self, db_session):
        """Test incrementing endorsement count."""
        user_id = uuid.uuid4()
        parent_id = uuid.uuid4()
        comment = TestComment(
            text="Test",
            user_id=user_id,
            parent_id=parent_id,
            parent_type="activity",
        )
        db_session.add(comment)
        db_session.commit()

        assert comment.endorsement_count == 0

        comment.increment_endorsement_count()
        db_session.commit()

        assert comment.endorsement_count == 1

    def test_comment_repr(self, db_session):
        """Test comment string representation."""
        user_id = uuid.uuid4()
        parent_id = uuid.uuid4()
        comment = TestComment(
            text="Test",
            user_id=user_id,
            parent_id=parent_id,
            parent_type="activity",
        )
        db_session.add(comment)
        db_session.commit()

        repr_str = repr(comment)
        assert "TestComment" in repr_str
