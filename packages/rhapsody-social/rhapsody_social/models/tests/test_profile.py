"""Tests for Profile model mixin."""

import uuid
from typing import Optional

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from rhapsody_social.models.profile import ProfileMixin

Base = declarative_base()


class TestProfile(ProfileMixin, Base):  # type: ignore[misc,valid-type]
    """Test implementation of ProfileMixin."""

    __tablename__ = "test_profiles"


class MockActivitySource:
    """Mock activity source for testing follow functionality."""

    def __init__(self, id: Optional[uuid.UUID] = None):
        self._id = id or uuid.uuid4()

    @property
    def id(self) -> uuid.UUID:
        return self._id


@pytest.fixture(scope="function")
def db_engine():  # type: ignore[no-untyped-def]
    """Create an in-memory SQLite engine for testing."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(db_engine):  # type: ignore[no-untyped-def]
    """Create a test database session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


class TestProfileMixin:
    """Tests for ProfileMixin."""

    def test_create_profile(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test creating a profile with mixin."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        assert profile.id is not None
        assert profile.user_id == user_id

    def test_profile_default_values(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test profile default values."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        assert profile.following is None or profile.following == []
        assert profile.created is not None
        assert profile.last_modified is not None

    def test_follow(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test following an activity source."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        source = MockActivitySource()
        profile.follow(source)
        db_session.commit()

        assert profile.following is not None
        assert source.id in profile.following

    def test_follow_multiple(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test following multiple sources."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        source1 = MockActivitySource()
        source2 = MockActivitySource()

        profile.follow(source1)
        profile.follow(source2)
        db_session.commit()

        assert len(profile.following) == 2
        assert source1.id in profile.following
        assert source2.id in profile.following

    def test_follow_duplicate_prevention(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test that following the same source twice doesn't duplicate."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        source = MockActivitySource()
        profile.follow(source)
        profile.follow(source)
        db_session.commit()

        assert len(profile.following) == 1

    def test_unfollow(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test unfollowing an activity source."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        source = MockActivitySource()
        profile.follow(source)
        db_session.commit()

        assert source.id in profile.following

        profile.unfollow(source.id)
        db_session.commit()

        assert source.id not in profile.following

    def test_unfollow_nonexistent(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test unfollowing a source not being followed."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        non_followed_id = uuid.uuid4()
        profile.unfollow(non_followed_id)
        db_session.commit()

        # Should not raise any errors

    def test_is_following(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test checking if following a source."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        source = MockActivitySource()
        other_source_id = uuid.uuid4()

        assert profile.is_following(source.id) is False

        profile.follow(source)
        db_session.commit()

        assert profile.is_following(source.id) is True
        assert profile.is_following(other_source_id) is False

    def test_profile_repr(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test profile string representation."""
        user_id = uuid.uuid4()
        profile = TestProfile(user_id=user_id)
        db_session.add(profile)
        db_session.commit()

        repr_str = repr(profile)
        assert "TestProfile" in repr_str
