# Code-Based Fixtures

Configuration-based fixtures (YAML, XML, JSON) are ideal for simple, declarative data. But some fixture data is complex enough that defining it in Python code is more natural -- entities with deeply nested relationships, computed values, long text content, or conditional logic.

**Code-based fixtures** use `InMemoryDataSource` as a bridge: you construct `ObjectDefinition` instances in Python and add them to an `InMemoryDataSource`, which then participates in the same populator pipeline as file-based data sources. The populator doesn't know the difference.

## The CodeFixture Pattern

A `CodeFixture` is a base class that standardizes how code-based fixtures produce data sources:

```python
from rhapsody.datatools.data_source import InMemoryDataSource


class CodeFixture:
    """Base class for code-based data fixtures."""

    def build(self) -> InMemoryDataSource:
        """Build and return a data source populated with object definitions."""
        ds = InMemoryDataSource()
        self.load(ds)
        return ds

    def load(self, ds: InMemoryDataSource) -> None:
        """Override to add ObjectDefinition instances to the data source."""
        raise NotImplementedError
```

Subclasses override `load()` to add `ObjectDefinition` instances. Calling `build()` returns a ready-to-use `InMemoryDataSource`.

## Writing a Code-Based Fixture

### Simple Example

```python
from rhapsody.datatools.data_source import InMemoryDataSource
from rhapsody.datatools.models import ObjectDefinition, Property

from myapp.models import User


class CodeFixture:
    def build(self) -> InMemoryDataSource:
        ds = InMemoryDataSource()
        self.load(ds)
        return ds

    def load(self, ds: InMemoryDataSource) -> None:
        raise NotImplementedError


class AdminUserFixture(CodeFixture):
    """Creates an admin user."""

    def load(self, ds: InMemoryDataSource) -> None:
        admin = ObjectDefinition(
            id="1",
            name="user-admin",
            obj_type=User,
            properties={
                "username": Property(name="username", value="admin"),
                "email": Property(name="email", value="admin@example.com"),
                "is_active": Property(name="is_active", value=True),
            },
        )
        ds.add(admin)
```

### With References Between Objects

Code-based fixtures support the same `ref` system as file-based fixtures. Properties with `ref` are resolved by the populator at runtime:

```python
from myapp.models import Character, Statblock


class HeroFixture(CodeFixture):
    """Creates a character with a statblock, referencing a user."""

    def load(self, ds: InMemoryDataSource) -> None:
        character = ObjectDefinition(
            id="100",
            name="character-hero",
            obj_type=Character,
            properties={
                "name": Property(name="name", value="Valeria Stormblade"),
                "slug": Property(name="slug", value="valeria-stormblade"),
                "owner": Property(name="owner", ref="user-admin"),  # resolved at runtime
                "privacy": Property(name="privacy", value="public"),
                "status": Property(name="status", value="published"),
            },
        )
        ds.add(character)

        statblock = ObjectDefinition(
            id="101",
            name="statblock-hero",
            obj_type=Statblock,
            properties={
                "name": Property(name="name", value="Valeria Stormblade"),
                "character": Property(name="character", ref="character-hero"),
                "owner": Property(name="owner", ref="user-admin"),
                "text": Property(name="text", value="## Valeria Stormblade\n..."),
            },
        )
        ds.add(statblock)
```

The `ref: user-admin` will be resolved by the populator -- it searches all data sources (including file-based ones loaded before this one) for an object with `name` or `id` matching `user-admin`.

### Abstract Objects in Code

You can define abstract objects in code, just as in YAML. Set `is_abstract=True` so the object is cached (available for `ref` resolution) but never persisted:

```python
class SharedUserFixture(CodeFixture):
    def load(self, ds: InMemoryDataSource) -> None:
        user = ObjectDefinition(
            id="42",
            name="user-jane",
            obj_type=User,
            is_abstract=True,  # cached but not persisted
            properties={
                "username": Property(name="username", value="jane_doe"),
                "email": Property(name="email", value="jane@example.com"),
            },
        )
        ds.add(user)
```

## Mixing Code and File Fixtures

The real power of code-based fixtures is that they work seamlessly alongside file-based fixtures. A single `get_data_sources()` function can return both `YamlDataSource` and `InMemoryDataSource` objects:

```python
import os
from rhapsody.datatools.yaml.data_source import YamlDataSource


# Fixture classes
CODE_FIXTURES = [
    AdminUserFixture,
    HeroFixture,
]


def get_data_sources():
    """Return all data sources -- file-based and code-based."""
    data_sources = []

    # 1. File-based: shared user definitions (YAML)
    data_dir = os.path.join(os.path.dirname(__file__), "resources", "data")
    users_file = os.path.join(data_dir, "users.yaml")
    if os.path.isfile(users_file):
        data_sources.append(YamlDataSource(file=users_file))

    # 2. Code-based: complex entities
    for fixture_cls in CODE_FIXTURES:
        data_sources.append(fixture_cls().build())

    return data_sources
```

References work across the boundary: a code-based fixture can `ref` an object defined in a YAML file, and vice versa. They all share the same populator cache.

## Complete Worked Example

This example shows a full, working setup that combines a YAML file for shared user definitions with code-based fixtures for characters and their statblocks.

### Project Layout

```
myapp/
├── models.py                   # SQLAlchemy models
├── fixtures/
│   ├── __init__.py             # get_data_sources() + fixture registry
│   ├── base.py                 # CodeFixture base class
│   └── valeria.py              # Character fixture
├── resources/
│   └── data/
│       └── users.yaml          # Shared user definitions
└── scripts/
    └── populate_db.py          # Entry point
```

### models.py

```python
import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, String, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, DeclarativeBase


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(255), nullable=False, unique=True)
    email = Column(String(255), nullable=False, unique=True)
    is_active = Column(Boolean, default=True)
    characters = relationship("Character", back_populates="owner")


class Character(Base):
    __tablename__ = "characters"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=False)
    privacy = Column(String(50), default="public")
    status = Column(String(50), default="draft")
    short_text = Column(Text, nullable=True)
    text = Column(Text, nullable=True)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="characters")
    statblocks = relationship("Statblock", back_populates="character")


class Statblock(Base):
    __tablename__ = "statblocks"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    text = Column(Text, nullable=True)
    character_id = Column(UUID(as_uuid=True), ForeignKey("characters.id"))
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    character = relationship("Character", back_populates="statblocks")
    owner = relationship("User")
```

### resources/data/users.yaml

Shared user definitions, marked `abstract` so they are cached for reference
resolution but not persisted by this service (the canonical user data lives
in a separate identity service):

```yaml
objects:
  - id: "550e8400-e29b-41d4-a716-446655440001"
    name: user-admin
    class: myapp.models.User
    abstract: true
    properties:
      - name: username
        value: admin
      - name: email
        value: admin@example.com
      - name: is_active
        type: bool
        value: true

  - id: "550e8400-e29b-41d4-a716-446655440002"
    name: user-jane
    class: myapp.models.User
    abstract: true
    properties:
      - name: username
        value: jane_doe
      - name: email
        value: jane@example.com
```

### fixtures/base.py

```python
from rhapsody.datatools.data_source import InMemoryDataSource


class CodeFixture:
    """Base class for code-based data fixtures."""

    def build(self) -> InMemoryDataSource:
        ds = InMemoryDataSource()
        self.load(ds)
        return ds

    def load(self, ds: InMemoryDataSource) -> None:
        raise NotImplementedError(
            f"{type(self).__name__} must implement the load() method."
        )
```

### fixtures/valeria.py

```python
from rhapsody.datatools.data_source import InMemoryDataSource
from rhapsody.datatools.models import ObjectDefinition, Property

from myapp.models import Character, Statblock

from .base import CodeFixture


class ValeriaFixture(CodeFixture):
    """Fixture for Valeria Stormblade, a fighter owned by user-jane."""

    def load(self, ds: InMemoryDataSource) -> None:
        character = ObjectDefinition(
            name="character-valeria",
            obj_type=Character,
            properties={
                "name": Property(name="name", value="Valeria Stormblade"),
                "slug": Property(name="slug", value="valeria-stormblade"),
                "owner": Property(name="owner", ref="user-jane"),
                "privacy": Property(name="privacy", value="public"),
                "status": Property(name="status", value="published"),
                "short_text": Property(
                    name="short_text",
                    value="A battle-hardened fighter with a heart of gold.",
                ),
                "text": Property(
                    name="text",
                    value=(
                        "## Valeria Stormblade\n"
                        "**Human Fighter 5**\n"
                        "**HP:** 44\n"
                        "**AC:** 18\n"
                    ),
                ),
            },
        )
        ds.add(character)

        statblock = ObjectDefinition(
            name="statblock-valeria",
            obj_type=Statblock,
            properties={
                "name": Property(name="name", value="Valeria Stormblade"),
                "character": Property(name="character", ref="character-valeria"),
                "owner": Property(name="owner", ref="user-jane"),
                "text": Property(
                    name="text",
                    value="**Str** 18, **Dex** 14, **Con** 16, **Int** 10, **Wis** 12, **Cha** 8",
                ),
            },
        )
        ds.add(statblock)
```

### fixtures/\_\_init\_\_.py

```python
import os
from typing import List, Union

from rhapsody.datatools.data_source import InMemoryDataSource
from rhapsody.datatools.yaml.data_source import YamlDataSource

from .valeria import ValeriaFixture

AnyDataSource = Union[YamlDataSource, InMemoryDataSource]

CODE_FIXTURES = [
    ValeriaFixture,
]


def get_data_sources() -> List[AnyDataSource]:
    """Return all fixture data sources -- file-based and code-based."""
    data_sources: List[AnyDataSource] = []

    data_dir = os.path.join(os.path.dirname(__file__), "..", "resources", "data")
    data_dir = os.path.abspath(data_dir)

    # 1. File-based: shared abstract user references (loaded first so
    #    code-based fixtures can ref them)
    users_file = os.path.join(data_dir, "users.yaml")
    if os.path.isfile(users_file):
        data_sources.append(YamlDataSource(file=users_file))

    # 2. Code-based: character fixtures
    for fixture_cls in CODE_FIXTURES:
        data_sources.append(fixture_cls().build())

    return data_sources
```

### scripts/populate_db.py

```python
from rhapsody.datatools.models import Query
from rhapsody.datatools.populator.database_populator import (
    DatabasePopulator,
    DatabaseAdapter,
)
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from myapp.models import Base
from myapp.fixtures import get_data_sources


class SQLAlchemyAdapter(DatabaseAdapter):
    def __init__(self, session: Session):
        self.session = session

    def add(self, instance):
        self.session.add(instance)

    def flush(self):
        self.session.flush()

    def query(self, query: Query):
        pass  # Not used in this example


def main():
    engine = create_engine("postgresql://localhost/myapp")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        adapter = SQLAlchemyAdapter(session)
        data_sources = get_data_sources()

        populator = DatabasePopulator(adapter=adapter, data_sources=data_sources)
        populator.run()

        session.commit()
        print(f"Populated {len(data_sources)} data sources.")


if __name__ == "__main__":
    main()
```

### What Happens at Runtime

1. The populator processes data sources in order.
2. First, `users.yaml` is loaded. The two user objects (`user-admin`, `user-jane`) are resolved, cached, but **not persisted** (they're abstract).
3. Next, `ValeriaFixture.build()` produces an `InMemoryDataSource` with two `ObjectDefinition`s.
4. The populator resolves `character-valeria`:
   - The `owner` property has `ref: user-jane` -- the populator finds `user-jane` in the cache (from the YAML data source) and assigns the resolved `User` instance.
   - The character is instantiated, properties are applied, and it's queued for persistence.
5. The populator resolves `statblock-valeria`:
   - `ref: character-valeria` resolves to the just-cached character instance.
   - `ref: user-jane` resolves to the same cached user.
   - The statblock is instantiated and queued.
6. Both the character and statblock are persisted through the `SQLAlchemyAdapter`.

## When to Use Code vs File Fixtures

| Scenario | Approach |
|---|---|
| Simple objects with scalar properties | YAML/JSON/XML |
| Shared abstract references (users, configs) | YAML (easy to read, shareable across services) |
| Complex nested entities (character + statblock + attributes) | Code-based |
| Large text content (markdown character sheets) | Code-based (multiline strings are cleaner in Python) |
| Computed or conditional values | Code-based |
| Data that needs to be version-controlled as structured config | YAML/JSON/XML |
| Fixtures shared across multiple services | YAML (copy the file to each service's `resources/data/`) |

The two approaches are not mutually exclusive. A common pattern is to use YAML for shared abstract references (users, game systems) and code for complex domain entities (characters, statblocks) that reference those shared objects.
