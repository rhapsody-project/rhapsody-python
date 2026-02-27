# Rhapsody Forum Usage

## Create a Topic Event

```python
from rhapsody_forum.events import TopicEvent, RhapsodyForumEvents

payload = TopicEvent(topic=topic, post=post, user=user, forum=forum)
event_name = RhapsodyForumEvents.NEW_TOPIC
```

## Repository-Backed Manager

```python
from rhapsody_forum.services import ForumManager

manager = ForumManager(repository=forum_repository)
manager.update_forum_activity_stats(forum=forum, topic=topic, post=post)
```

## Build Schemas

```python
from rhapsody_forum.schemas import TopicCreate

topic = TopicCreate(title="Hello", text="First post", user_id="user-1")
```
