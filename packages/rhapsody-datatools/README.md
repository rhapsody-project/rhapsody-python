# Rhapsody DataTools

A data fixture framework for defining, resolving, and persisting object graphs from XML, JSON, and YAML files. Rhapsody DataTools supports references between objects, property inheritance, query-based lookups, type conversion, and pluggable persistence backends.

## Core Concepts

- **Object Definitions** define typed objects with properties, supporting inheritance and abstract/transient markers. See [docs/objects.md](docs/objects.md).
- **Properties** assign values to object fields via literal values, references, queries, or field accessors. See [docs/properties.md](docs/properties.md).
- **Queries** look up previously persisted objects by statement (SQL, MongoDB filter, etc.). See [docs/queries.md](docs/queries.md).
- **References** resolve cross-object dependencies by `name` or `id`, even across files. See [docs/references.md](docs/references.md).
- **Data Sources** parse fixture files in XML, JSON, or YAML format. See [docs/data-sources.md](docs/data-sources.md).
- **Code-Based Fixtures** define complex objects programmatically in Python, using `InMemoryDataSource` alongside file-based fixtures. See [docs/code-fixtures.md](docs/code-fixtures.md).

## Quick Start

### Installation

```bash
pip install rhapsody-datatools
```

Or with `uv`:

```bash
uv add rhapsody-datatools
```

### Define a Fixture File

**YAML** (`users.yaml`) -- using compact property syntax:

```yaml
objects:
  - id: "1"
    name: user-jane
    class: myapp.models.User
    properties:
      - username: jane_doe
      - email: jane@example.com
      - active: true

# Equivalent concise mapping form:
objects:
  - id: "1"
    name: user-jane
    class: myapp.models.User
    properties:
      username: jane_doe
      email: jane@example.com
      active: true
```

The compact syntax infers types from native YAML values. For properties
that need explicit type conversion (e.g. `datetime`), use the standard
format with `name`/`type`/`value` keys. See
[docs/properties.md](docs/properties.md#compact-syntax-yamljson) for details.

**XML** (`users.xml`):

```xml
<data>
  <object id="1" name="user-jane" class="myapp.models.User">
    <property name="username" value="jane_doe" />
    <property name="email" value="jane@example.com" />
    <property name="active" type="bool" value="true" />
  </object>
</data>
```

**JSON** (`users.json`):

```json
{
  "objects": [
    {
      "id": "1",
      "name": "user-jane",
      "class": "myapp.models.User",
      "properties": [
        { "name": "username", "value": "jane_doe" },
        { "name": "email", "value": "jane@example.com" },
        { "name": "active", "type": "bool", "value": true }
      ]
    }
  ]
}
```

### Load and Populate

```python
from rhapsody.datatools.yaml.data_source import YamlDataSource
from rhapsody.datatools.populator.database_populator import (
    DatabasePopulator, DatabaseAdapter,
)

# Create a database adapter for your ORM (e.g. SQLAlchemy)
class SQLAlchemyAdapter(DatabaseAdapter):
    def __init__(self, session):
        self.session = session

    def add(self, instance):
        self.session.add(instance)

    def flush(self):
        self.session.flush()

    def query(self, query):
        # Execute query.statement against the database
        ...

adapter = SQLAlchemyAdapter(db_session)
data_source = YamlDataSource(file="users.yaml")

populator = DatabasePopulator(adapter=adapter, data_sources=[data_source])
populator.run()
```

## Architecture

```
Fixture File (XML/JSON/YAML)     Python Code (CodeFixture)
        |                                |
        v                                v
    FileDataSource                InMemoryDataSource
        |                                |
        +---------- DataSource ----------+
                        |
                        v
                  ObjectDefinition   -- container: type + properties + flags
                        |
                        v
               resolve_object_definition()
                        |
                        +-- resolve properties (values, refs, queries)
                        +-- instantiate object type
                        +-- apply properties to instance
                        |
                        v
                    Populator        -- cache, queue, persist
                        |
                        v
               Persistence Layer     -- database, in-memory, or noop
```

### Lifecycle

1. **Parse** -- The data source reads the fixture file into an internal representation (XML tree, Python dict).
2. **Prepare** -- Object identifiers (`id` and `name`) are indexed so references can be resolved.
3. **Handle** -- Each object definition is resolved: its type is instantiated, properties are resolved (including following references and running queries), and the result is cached and queued.
4. **Save** -- The populator persists queued objects through its adapter.

### Populators

| Populator | Purpose |
|---|---|
| `DatabasePopulator` | Persists objects through a `DatabaseAdapter` (e.g. SQLAlchemy session) |
| `InMemoryPopulator` | Stores objects in a list; useful for testing |
| `NoopPopulator` | Does nothing; useful for dry runs |

### Data Sources

| Data Source | Format | Parser |
|---|---|---|
| `XmlDataSource` | XML | `xml/parser.py` (ElementTree) |
| `YamlDataSource` | YAML | `dict_parser.py` (shared) |
| `JsonDataSource` | JSON | `dict_parser.py` (shared) |
| `InMemoryDataSource` | Programmatic | Direct `ObjectDefinition` instances |

## Documentation

- [Object Definitions](docs/objects.md) -- defining objects, inheritance, abstract/transient
- [Properties](docs/properties.md) -- values, types, refs, queries, fields, embedded objects
- [Queries](docs/queries.md) -- SQL, MongoDB, and in-memory query lookups
- [References](docs/references.md) -- cross-object and cross-file reference resolution
- [Data Sources](docs/data-sources.md) -- format-specific examples and comparison
- [Code-Based Fixtures](docs/code-fixtures.md) -- programmatic fixtures with InMemoryDataSource, mixing code and file fixtures

## Type Conversion

The `ConverterFactory` handles value type conversion. Supported types:

| Type name | Aliases | Result |
|---|---|---|
| `bool` | `boolean` | `True` / `False` |
| `int` | `integer` | Integer |
| `float` | `double` | Float |
| `str` | `string`, `text` | String |
| `datetime` | `date` | `datetime` object (via `arrow`) |
| `timestamp` | -- | Integer Unix timestamp |
| `none` | `null` | `None` |

Custom converters can be registered:

```python
from rhapsody.datatools.converter import ConverterFactory

ConverterFactory.register_converter("custom_type", MyConverter)
```

## Testing

```bash
uv run --project backend/packages/rhapsody-datatools \
  --with pytest --with mock --with pytest-mock \
  python -m pytest backend/packages/rhapsody-datatools -q
```
