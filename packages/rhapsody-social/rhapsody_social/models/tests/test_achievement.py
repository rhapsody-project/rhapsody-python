"""Tests for Achievement model mixin."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from rhapsody_social.models.achievement import AchievementMixin

Base = declarative_base()


class TestAchievement(AchievementMixin, Base):  # type: ignore[misc,valid-type]
    """Test implementation of AchievementMixin."""

    __tablename__ = "test_achievements"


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


class TestAchievementMixin:
    """Tests for AchievementMixin."""

    def test_create_achievement(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test creating an achievement with mixin."""
        achievement = TestAchievement(
            name="First Post",
            description="Create your first post",
        )
        db_session.add(achievement)
        db_session.commit()

        assert achievement.id is not None
        assert achievement.name == "First Post"
        assert achievement.description == "Create your first post"

    def test_achievement_default_values(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test achievement default values."""
        achievement = TestAchievement(name="Test")
        db_session.add(achievement)
        db_session.commit()

        assert achievement.created is not None

    def test_achievement_with_icon(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test achievement with icon."""
        achievement = TestAchievement(
            name="Gold Star",
            icon="/images/badges/gold-star.png",
        )
        db_session.add(achievement)
        db_session.commit()

        assert achievement.icon == "/images/badges/gold-star.png"

    def test_achievement_optional_fields(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test achievement with optional fields as None."""
        achievement = TestAchievement(
            name="Basic Badge",
            description=None,
            icon=None,
        )
        db_session.add(achievement)
        db_session.commit()

        assert achievement.description is None
        assert achievement.icon is None

    def test_achievement_repr(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test achievement string representation."""
        achievement = TestAchievement(name="Master Poster")
        db_session.add(achievement)
        db_session.commit()

        repr_str = repr(achievement)
        assert "TestAchievement" in repr_str
        assert "Master Poster" in repr_str
