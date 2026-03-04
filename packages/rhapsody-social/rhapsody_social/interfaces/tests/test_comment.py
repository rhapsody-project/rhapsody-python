"""Tests for Comment interfaces."""

import uuid
from datetime import datetime
from typing import List, Optional

from rhapsody_social.interfaces.comment import (
    CommentableInterface,
    CommentInterface,
)


class MockComment:
    """Mock implementation of CommentInterface."""

    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        text: str = "Test comment",
        user_id: Optional[uuid.UUID] = None,
        parent_id: Optional[uuid.UUID] = None,
        endorsement_count: int = 0,
        created: Optional[datetime] = None,
    ):
        self._id = id or uuid.uuid4()
        self._text = text
        self._user_id = user_id or uuid.uuid4()
        self._parent_id = parent_id
        self._endorsement_count = endorsement_count
        self._created = created or datetime.utcnow()

    @property
    def id(self) -> uuid.UUID:
        return self._id

    @property
    def text(self) -> str:
        return self._text

    @property
    def user_id(self) -> uuid.UUID:
        return self._user_id

    @property
    def parent_id(self) -> Optional[uuid.UUID]:
        return self._parent_id

    @property
    def endorsement_count(self) -> int:
        return self._endorsement_count

    @property
    def created(self) -> datetime:
        return self._created


class MockCommentable:
    """Mock implementation of CommentableInterface."""

    def __init__(self) -> None:
        self._comments: List[MockComment] = []

    @property
    def comments(self) -> List[MockComment]:
        return self._comments

    def add_comment(self, comment: MockComment) -> None:
        self._comments.append(comment)


class TestCommentInterface:
    """Tests for CommentInterface protocol."""

    def test_comment_implements_protocol(self) -> None:
        """Test that MockComment implements the protocol."""
        comment = MockComment()
        assert isinstance(comment, CommentInterface)

    def test_comment_has_required_properties(self) -> None:
        """Test that comment has all required properties."""
        comment_id = uuid.uuid4()
        user_id = uuid.uuid4()
        parent_id = uuid.uuid4()
        now = datetime.utcnow()

        comment = MockComment(
            id=comment_id,
            text="This is a comment",
            user_id=user_id,
            parent_id=parent_id,
            endorsement_count=10,
            created=now,
        )

        assert comment.id == comment_id
        assert comment.text == "This is a comment"
        assert comment.user_id == user_id
        assert comment.parent_id == parent_id
        assert comment.endorsement_count == 10
        assert comment.created == now

    def test_comment_parent_optional(self) -> None:
        """Test that parent_id is optional (for top-level comments)."""
        comment = MockComment(parent_id=None)
        assert comment.parent_id is None


class TestCommentableInterface:
    """Tests for CommentableInterface protocol."""

    def test_commentable_implements_protocol(self) -> None:
        """Test that MockCommentable implements the protocol."""
        commentable = MockCommentable()
        assert isinstance(commentable, CommentableInterface)  # type: ignore[unreachable]

    def test_commentable_starts_empty(self) -> None:
        """Test that commentable starts with no comments."""
        commentable = MockCommentable()
        assert commentable.comments == []

    def test_add_comment(self) -> None:
        """Test adding a comment to a commentable."""
        commentable = MockCommentable()
        comment = MockComment(text="First comment")

        commentable.add_comment(comment)

        assert len(commentable.comments) == 1
        assert commentable.comments[0].text == "First comment"

    def test_add_multiple_comments(self) -> None:
        """Test adding multiple comments."""
        commentable = MockCommentable()
        comment1 = MockComment(text="First")
        comment2 = MockComment(text="Second")

        commentable.add_comment(comment1)
        commentable.add_comment(comment2)

        assert len(commentable.comments) == 2
