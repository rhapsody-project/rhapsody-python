"""
Rhapsody Social - Base library for social networking features.

This library provides abstract base models, interfaces (protocols), and mixins
for implementing social features like activities, comments, endorsements,
profiles, and reputation systems.
"""

__version__ = "1.0.0"

from rhapsody_social.interfaces import (
    AchievementInterface,
    ActivityInterface,
    ActivitySourceInterface,
    CommentableInterface,
    CommentInterface,
    ContentInterface,
    EndorsableInterface,
    EndorsementInterface,
    LinkInterface,
    ProfileInterface,
    ReputationInterface,
    ShareableInterface,
    SocialContextInterface,
)
from rhapsody_social.models import (
    Achievement,
    Activity,
    Comment,
    Content,
    Endorsement,
    Link,
    Profile,
    Reputation,
)

__all__ = [
    # Interfaces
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
    # Models
    "Activity",
    "Achievement",
    "Comment",
    "Content",
    "Endorsement",
    "Link",
    "Profile",
    "Reputation",
]
