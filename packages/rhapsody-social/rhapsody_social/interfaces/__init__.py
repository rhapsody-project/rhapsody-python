"""Protocol interfaces for rhapsody-social."""

from rhapsody_social.interfaces.achievement import AchievementInterface
from rhapsody_social.interfaces.activity import (
    ActivityInterface,
    ActivitySourceInterface,
)
from rhapsody_social.interfaces.comment import CommentableInterface, CommentInterface
from rhapsody_social.interfaces.content import ContentInterface
from rhapsody_social.interfaces.endorsement import (
    EndorsableInterface,
    EndorsementInterface,
)
from rhapsody_social.interfaces.link import LinkInterface
from rhapsody_social.interfaces.profile import ProfileInterface
from rhapsody_social.interfaces.reputation import ReputationInterface
from rhapsody_social.interfaces.shareable import ShareableInterface
from rhapsody_social.interfaces.social_context import SocialContextInterface

__all__ = [
    "ActivityInterface",
    "ActivitySourceInterface",
    "AchievementInterface",
    "CommentableInterface",
    "CommentInterface",
    "ContentInterface",
    "EndorsableInterface",
    "EndorsementInterface",
    "LinkInterface",
    "ProfileInterface",
    "ReputationInterface",
    "ShareableInterface",
    "SocialContextInterface",
]
