"""Tests for Endorsement interfaces."""

import uuid
from datetime import datetime
from typing import List, Optional

from rhapsody_social.interfaces.endorsement import (
    EndorsableInterface,
    EndorsementInterface,
)


class MockEndorsement:
    """Mock implementation of EndorsementInterface."""

    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        user_id: Optional[uuid.UUID] = None,
        endorsed_id: Optional[uuid.UUID] = None,
        endorsed_type: str = "activity",
        date: Optional[datetime] = None,
    ):
        self._id = id or uuid.uuid4()
        self._user_id = user_id or uuid.uuid4()
        self._endorsed_id = endorsed_id or uuid.uuid4()
        self._endorsed_type = endorsed_type
        self._date = date or datetime.utcnow()

    @property
    def id(self) -> uuid.UUID:
        return self._id

    @property
    def user_id(self) -> uuid.UUID:
        return self._user_id

    @property
    def endorsed_id(self) -> uuid.UUID:
        return self._endorsed_id

    @property
    def endorsed_type(self) -> str:
        return self._endorsed_type

    @property
    def date(self) -> datetime:
        return self._date


class MockEndorsable:
    """Mock implementation of EndorsableInterface."""

    def __init__(self) -> None:
        self._endorsement_count = 0
        self._endorsements: List[MockEndorsement] = []

    @property
    def endorsement_count(self) -> int:
        return self._endorsement_count

    @property
    def endorsements(self) -> List[MockEndorsement]:
        return self._endorsements

    def add_endorsement(self, endorsement: MockEndorsement) -> None:
        self._endorsements.append(endorsement)
        self.increment_endorsement_count()

    def increment_endorsement_count(self) -> None:
        self._endorsement_count += 1


class TestEndorsementInterface:
    """Tests for EndorsementInterface protocol."""

    def test_endorsement_implements_protocol(self) -> None:
        """Test that MockEndorsement implements the protocol."""
        endorsement = MockEndorsement()
        assert isinstance(endorsement, EndorsementInterface)

    def test_endorsement_has_required_properties(self) -> None:
        """Test that endorsement has all required properties."""
        endorsement_id = uuid.uuid4()
        user_id = uuid.uuid4()
        endorsed_id = uuid.uuid4()
        now = datetime.utcnow()

        endorsement = MockEndorsement(
            id=endorsement_id,
            user_id=user_id,
            endorsed_id=endorsed_id,
            endorsed_type="comment",
            date=now,
        )

        assert endorsement.id == endorsement_id
        assert endorsement.user_id == user_id
        assert endorsement.endorsed_id == endorsed_id
        assert endorsement.endorsed_type == "comment"
        assert endorsement.date == now


class TestEndorsableInterface:
    """Tests for EndorsableInterface protocol."""

    def test_endorsable_implements_protocol(self) -> None:
        """Test that MockEndorsable implements the protocol."""
        endorsable = MockEndorsable()
        assert isinstance(endorsable, EndorsableInterface)  # type: ignore[unreachable]

    def test_endorsable_starts_with_zero_count(self) -> None:
        """Test that endorsable starts with zero endorsement count."""
        endorsable = MockEndorsable()
        assert endorsable.endorsement_count == 0
        assert endorsable.endorsements == []

    def test_add_endorsement(self) -> None:
        """Test adding an endorsement."""
        endorsable = MockEndorsable()
        endorsement = MockEndorsement()

        endorsable.add_endorsement(endorsement)

        assert len(endorsable.endorsements) == 1
        assert endorsable.endorsement_count == 1

    def test_increment_endorsement_count(self) -> None:
        """Test incrementing endorsement count."""
        endorsable = MockEndorsable()

        endorsable.increment_endorsement_count()
        endorsable.increment_endorsement_count()

        assert endorsable.endorsement_count == 2

    def test_add_multiple_endorsements(self) -> None:
        """Test adding multiple endorsements."""
        endorsable = MockEndorsable()

        for i in range(5):
            endorsable.add_endorsement(MockEndorsement())

        assert endorsable.endorsement_count == 5
        assert len(endorsable.endorsements) == 5
