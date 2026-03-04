"""Tests for Link model mixin."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from rhapsody_social.models.link import LinkMixin

Base = declarative_base()


class TestLink(LinkMixin, Base):  # type: ignore[misc,valid-type]
    """Test implementation of LinkMixin."""

    __tablename__ = "test_links"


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


class TestLinkMixin:
    """Tests for LinkMixin."""

    def test_create_link(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test creating a link with mixin."""
        link = TestLink(
            url="https://example.com/article",
            summary="An interesting article",
        )
        db_session.add(link)
        db_session.commit()

        assert link.id is not None
        assert link.url == "https://example.com/article"
        assert link.summary == "An interesting article"

    def test_link_default_values(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test link default values."""
        link = TestLink(url="https://example.com")
        db_session.add(link)
        db_session.commit()

        assert link.created is not None

    def test_link_with_preview_images(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test link with preview images."""
        link = TestLink(
            url="https://example.com",
            preview_images=[
                "https://example.com/img1.jpg",
                "https://example.com/img2.jpg",
            ],
        )
        db_session.add(link)
        db_session.commit()

        assert link.preview_images is not None
        assert len(link.preview_images) == 2

    def test_link_with_type(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test link with link type."""
        link = TestLink(
            url="https://youtube.com/watch?v=abc123",
            link_type="video",
        )
        db_session.add(link)
        db_session.commit()

        assert link.link_type == "video"

    def test_link_optional_fields(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test link with optional fields as None."""
        link = TestLink(
            url="https://example.com",
            summary=None,
            preview_images=None,
            link_type=None,
        )
        db_session.add(link)
        db_session.commit()

        assert link.summary is None
        assert link.preview_images is None
        assert link.link_type is None

    def test_link_repr(self, db_session) -> None:  # type: ignore[no-untyped-def]
        """Test link string representation."""
        link = TestLink(url="https://example.com/very/long/url/path/to/resource")
        db_session.add(link)
        db_session.commit()

        repr_str = repr(link)
        assert "TestLink" in repr_str
        assert "example.com" in repr_str
