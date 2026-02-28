"""Tests for Activity model mixin."""

import uuid
from datetime import datetime

import pytest
from sqlalchemy import Column, ForeignKey, create_engine
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from rhapsody_social.models.activity import ActivityMixin

Base = declarative_base()


class TestActivity(ActivityMixin, Base):
    """Test implementation of ActivityMixin."""

    __tablename__ = "test_activities"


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


class TestActivityMixin:
    """Tests for ActivityMixin."""

    def test_create_activity(self, db_session):
        """Test creating an activity with mixin."""
        user_id = uuid.uuid4()
        activity = TestActivity(
            text="Hello world",
            activity_type="post",
            user_id=user_id,
        )
        db_session.add(activity)
        db_session.commit()

        assert activity.id is not None
        assert activity.text == "Hello world"
        assert activity.activity_type == "post"
        assert activity.user_id == user_id

    def test_activity_default_values(self, db_session):
        """Test activity default values."""
        user_id = uuid.uuid4()
        activity = TestActivity(user_id=user_id)
        db_session.add(activity)
        db_session.commit()

        assert activity.activity_type == "post"
        assert activity.endorsement_count == 0
        assert activity.share_count == 0
        assert activity.created is not None
        assert activity.last_modified is not None

    def test_increment_endorsement_count(self, db_session):
        """Test incrementing endorsement count."""
        user_id = uuid.uuid4()
        activity = TestActivity(user_id=user_id)
        db_session.add(activity)
        db_session.commit()

        assert activity.endorsement_count == 0

        activity.increment_endorsement_count()
        db_session.commit()

        assert activity.endorsement_count == 1

    def test_increment_share_count(self, db_session):
        """Test incrementing share count."""
        user_id = uuid.uuid4()
        activity = TestActivity(user_id=user_id)
        db_session.add(activity)
        db_session.commit()

        assert activity.share_count == 0

        activity.increment_share_count()
        db_session.commit()

        assert activity.share_count == 1

    def test_activity_repr(self, db_session):
        """Test activity string representation."""
        user_id = uuid.uuid4()
        activity = TestActivity(user_id=user_id, activity_type="share")
        db_session.add(activity)
        db_session.commit()

        repr_str = repr(activity)
        assert "TestActivity" in repr_str
        assert "share" in repr_str

    def test_activity_with_source(self, db_session):
        """Test activity with source information."""
        user_id = uuid.uuid4()
        source_id = uuid.uuid4()
        activity = TestActivity(
            user_id=user_id,
            source_id=source_id,
            source_type="chronicle",
        )
        db_session.add(activity)
        db_session.commit()

        assert activity.source_id == source_id
        assert activity.source_type == "chronicle"

    def test_activity_text_optional(self, db_session):
        """Test that activity text is optional."""
        user_id = uuid.uuid4()
        activity = TestActivity(user_id=user_id, text=None)
        db_session.add(activity)
        db_session.commit()

        assert activity.text is None
