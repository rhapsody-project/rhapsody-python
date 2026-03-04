"""Tests for Endorsement model mixin."""

import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from rhapsody_social.models.endorsement import EndorsementMixin

Base = declarative_base()


class TestEndorsement(EndorsementMixin, Base):  # type: ignore[misc,valid-type]
    """Test implementation of EndorsementMixin."""

    __tablename__ = "test_endorsements"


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


class TestEndorsementMixin:
    """Tests for EndorsementMixin."""

    def test_create_endorsement(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test creating an endorsement with mixin."""
        user_id = uuid.uuid4()
        endorsed_id = uuid.uuid4()
        endorsement = TestEndorsement(
            user_id=user_id,
            endorsed_id=endorsed_id,
            endorsed_type="activity",
        )
        db_session.add(endorsement)
        db_session.commit()

        assert endorsement.id is not None
        assert endorsement.user_id == user_id
        assert endorsement.endorsed_id == endorsed_id
        assert endorsement.endorsed_type == "activity"

    def test_endorsement_default_values(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test endorsement default values."""
        user_id = uuid.uuid4()
        endorsed_id = uuid.uuid4()
        endorsement = TestEndorsement(
            user_id=user_id,
            endorsed_id=endorsed_id,
            endorsed_type="comment",
        )
        db_session.add(endorsement)
        db_session.commit()

        assert endorsement.date is not None

    def test_endorsement_different_types(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test endorsements for different content types."""
        user_id = uuid.uuid4()

        activity_endorsement = TestEndorsement(
            user_id=user_id,
            endorsed_id=uuid.uuid4(),
            endorsed_type="activity",
        )
        comment_endorsement = TestEndorsement(
            user_id=user_id,
            endorsed_id=uuid.uuid4(),
            endorsed_type="comment",
        )

        db_session.add_all([activity_endorsement, comment_endorsement])
        db_session.commit()

        assert activity_endorsement.endorsed_type == "activity"
        assert comment_endorsement.endorsed_type == "comment"

    def test_endorsement_repr(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test endorsement string representation."""
        user_id = uuid.uuid4()
        endorsed_id = uuid.uuid4()
        endorsement = TestEndorsement(
            user_id=user_id,
            endorsed_id=endorsed_id,
            endorsed_type="activity",
        )
        db_session.add(endorsement)
        db_session.commit()

        repr_str = repr(endorsement)
        assert "TestEndorsement" in repr_str
