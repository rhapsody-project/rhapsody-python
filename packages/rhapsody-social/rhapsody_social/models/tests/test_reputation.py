"""Tests for Reputation model mixin."""

import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from rhapsody_social.models.reputation import ReputationMixin

Base = declarative_base()


class TestReputation(ReputationMixin, Base):  # type: ignore[misc,valid-type]
    """Test implementation of ReputationMixin."""

    __tablename__ = "test_reputations"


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


class TestReputationMixin:
    """Tests for ReputationMixin."""

    def test_create_reputation(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test creating a reputation record with mixin."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        assert reputation.id is not None
        assert reputation.user_id == user_id

    def test_reputation_default_values(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test reputation default values."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        assert reputation.value == 0
        assert reputation.total_earned == 0
        assert reputation.created is not None
        assert reputation.last_modified is not None

    def test_add_reputation(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test adding to reputation."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        reputation.add(10)
        db_session.commit()

        assert reputation.value == 10
        assert reputation.total_earned == 10

    def test_add_reputation_multiple_times(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test adding reputation multiple times."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        reputation.add(5)
        reputation.add(15)
        reputation.add(10)
        db_session.commit()

        assert reputation.value == 30
        assert reputation.total_earned == 30

    def test_subtract_reputation(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test subtracting from reputation."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        reputation.add(20)
        reputation.subtract(5)
        db_session.commit()

        assert reputation.value == 15
        assert reputation.total_earned == 20  # total_earned unchanged

    def test_reputation_can_go_negative(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test that reputation can become negative."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        reputation.subtract(10)
        db_session.commit()

        assert reputation.value == -10
        assert reputation.total_earned == 0

    def test_add_negative_amount_not_tracked(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test that negative amounts are not added to total_earned."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        reputation.add(-5)
        db_session.commit()

        assert reputation.value == -5
        assert reputation.total_earned == 0  # negative not added to earned

    def test_reputation_repr(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test reputation string representation."""
        user_id = uuid.uuid4()
        reputation = TestReputation(user_id=user_id)
        db_session.add(reputation)
        db_session.commit()

        reputation.add(100)
        db_session.commit()

        repr_str = repr(reputation)
        assert "TestReputation" in repr_str
        assert "100" in repr_str
