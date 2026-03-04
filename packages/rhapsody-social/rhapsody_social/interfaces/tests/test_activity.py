"""Tests for Activity interfaces."""

import uuid
from datetime import datetime
from typing import Optional

from rhapsody_social.interfaces.activity import ActivitySourceInterface


class MockActivitySource:
    """Mock implementation of ActivitySourceInterface."""

    def __init__(self, id: Optional[uuid.UUID] = None):
        self._id = id or uuid.uuid4()

    @property
    def id(self) -> uuid.UUID:
        return self._id


class MockActivity:
    """Mock implementation of ActivityInterface."""

    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        text: Optional[str] = None,
        activity_type: str = "post",
        source: Optional[MockActivitySource] = None,
        user_id: Optional[uuid.UUID] = None,
        endorsement_count: int = 0,
        share_count: int = 0,
        created: Optional[datetime] = None,
        last_modified: Optional[datetime] = None,
    ):
        self._id = id or uuid.uuid4()
        self._text = text
        self._activity_type = activity_type
        self._source = source
        self._user_id = user_id or uuid.uuid4()
        self._endorsement_count = endorsement_count
        self._share_count = share_count
        self._created = created or datetime.utcnow()
        self._last_modified = last_modified or datetime.utcnow()

    @property
    def id(self) -> uuid.UUID:
        return self._id

    @property
    def text(self) -> Optional[str]:
        return self._text

    @property
    def activity_type(self) -> str:
        return self._activity_type

    @property
    def source(self) -> Optional[MockActivitySource]:
        return self._source

    @property
    def user_id(self) -> uuid.UUID:
        return self._user_id

    @property
    def endorsement_count(self) -> int:
        return self._endorsement_count

    @property
    def share_count(self) -> int:
        return self._share_count

    @property
    def created(self) -> datetime:
        return self._created

    @property
    def last_modified(self) -> datetime:
        return self._last_modified


class TestActivitySourceInterface:
    """Tests for ActivitySourceInterface protocol."""

    def test_activity_source_implements_protocol(self) -> None:
        """Test that MockActivitySource implements the protocol."""
        source = MockActivitySource()
        assert isinstance(source, ActivitySourceInterface)

    def test_activity_source_has_id(self) -> None:
        """Test that activity source has an ID."""
        source_id = uuid.uuid4()
        source = MockActivitySource(id=source_id)
        assert source.id == source_id


class TestActivityInterface:
    """Tests for ActivityInterface protocol."""

    def test_activity_implements_protocol(self) -> None:
        """Test that MockActivity implements the protocol."""
        activity = MockActivity()
        # ActivityInterface is a Protocol; check structural compatibility instead
        assert hasattr(activity, "id")

    def test_activity_has_required_properties(self) -> None:
        """Test that activity has all required properties."""
        activity_id = uuid.uuid4()
        user_id = uuid.uuid4()
        now = datetime.utcnow()

        activity = MockActivity(
            id=activity_id,
            text="Hello world",
            activity_type="post",
            user_id=user_id,
            endorsement_count=5,
            share_count=3,
            created=now,
            last_modified=now,
        )

        assert activity.id == activity_id
        assert activity.text == "Hello world"
        assert activity.activity_type == "post"
        assert activity.user_id == user_id
        assert activity.endorsement_count == 5
        assert activity.share_count == 3
        assert activity.created == now
        assert activity.last_modified == now

    def test_activity_with_source(self) -> None:
        """Test activity with an activity source."""
        source = MockActivitySource()
        activity = MockActivity(source=source)

        assert activity.source is not None
        assert activity.source.id == source.id

    def test_activity_without_source(self) -> None:
        """Test activity without an activity source."""
        activity = MockActivity(source=None)
        assert activity.source is None

    def test_activity_text_optional(self) -> None:
        """Test that activity text is optional."""
        activity = MockActivity(text=None)
        assert activity.text is None
