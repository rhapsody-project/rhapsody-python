# Data Sources

A **data source** loads fixture data from a specific format (XML, JSON, YAML, or in-memory), parses it into `ObjectDefinition` instances, resolves references and properties, and queues the results for persistence.

## Data Source Types

| Class | Format | Parser Module | File Extension |
|---|---|---|---|
| `XmlDataSource` | XML | `xml/parser.py` | `.xml` |
| `YamlDataSource` | YAML | `yaml/parser.py` (delegates to `dict_parser.py`) | `.yaml`, `.yml` |
| `JsonDataSource` | JSON | `json/parser.py` (delegates to `dict_parser.py`) | `.json` |
| `InMemoryDataSource` | Programmatic | N/A | N/A |
| `NoOpDataSource` | None | N/A | N/A |

JSON and YAML both parse into Python dicts and share the same parsing logic in `dict_parser.py`. XML has its own parser that handles ElementTree-specific concerns (attributes vs. child elements, text content).

## File Structure

All file-based data sources expect a top-level structure with `objects` and optional `queries`:

### YAML

```yaml
queries:
  - id: query-name
    statement: "..."
    type: myapp.models.SomeModel

objects:
  - id: "123"
    name: object-name
    class: myapp.models.SomeModel
    properties:
      - name: field_name
        value: field_value
```

### XML

```xml
<data>
  <query id="query-name"
         statement="..."
         type="myapp.models.SomeModel" />

  <object id="123" name="object-name" class="myapp.models.SomeModel">
    <property name="field_name" value="field_value" />
  </object>
</data>
```

The XML root element can be any tag name (typically `<data>` or `<fixtures>`). Objects and queries are direct children of the root.

### JSON

```json
{
  "queries": [
    {
      "id": "query-name",
      "statement": "...",
      "type": "myapp.models.SomeModel"
    }
  ],
  "objects": [
    {
      "id": "123",
      "name": "object-name",
      "class": "myapp.models.SomeModel",
      "properties": [
        { "name": "field_name", "value": "field_value" }
      ]
    }
  ]
}
```

## Processing Lifecycle

Every data source follows the same lifecycle:

### 1. Prepare

The data source parses the file and builds an index of all object identifiers (`id` and `name`). This index is used later for reference resolution.

```
File -> Parse (XML tree / Python dict)
     -> Index all objects by id
     -> Index all objects by name
     -> Mark as prepared
```

No objects are resolved during preparation. The index only records which keys exist in this data source.

### 2. Handle

The data source iterates through queries first, then objects:

```
For each query:
    Parse query -> Execute via populator -> Cache result by query id

For each object:
    Parse ObjectDefinition
    -> Resolve (instantiate, resolve properties, follow refs)
    -> Cache by id and name
    -> Queue for persistence
    -> Save (flush to persistence layer)
```

Objects are resolved and saved one at a time. This ensures that each object is available in the cache before the next object is processed.

## Format Comparison

### Object Definition

**YAML:**
```yaml
objects:
  - id: "536cc7a991a4cba81500004f"
    name: user-swquinn
    class: myapp.models.User
    abstract: true
    properties:
      - name: handle
        value: swquinn
      - name: email
        value: sean@example.com
      - name: created_at
        type: datetime
        value: "2024-01-15T10:30:00"
```

**XML:**
```xml
<object id="536cc7a991a4cba81500004f" name="user-swquinn"
        class="myapp.models.User" abstract="true">
  <property name="handle" value="swquinn" />
  <property name="email" value="sean@example.com" />
  <property name="created_at" type="datetime" value="2024-01-15T10:30:00" />
</object>
```

**JSON:**
```json
{
  "id": "536cc7a991a4cba81500004f",
  "name": "user-swquinn",
  "class": "myapp.models.User",
  "abstract": true,
  "properties": [
    { "name": "handle", "value": "swquinn" },
    { "name": "email", "value": "sean@example.com" },
    { "name": "created_at", "type": "datetime", "value": "2024-01-15T10:30:00" }
  ]
}
```

### References

**YAML:**
```yaml
properties:
  - name: author
    ref: user-swquinn
```

**XML:**
```xml
<property name="author" ref="user-swquinn" />
```

**JSON:**
```json
{ "name": "author", "ref": "user-swquinn" }
```

### Embedded Objects

**YAML:**
```yaml
properties:
  - name: metadata
    value:
      object:
        class: myapp.models.Metadata
        properties:
          - name: version
            type: int
            value: 1
```

**XML:**
```xml
<property name="metadata">
  <object class="myapp.models.Metadata">
    <property name="version" type="int" value="1" />
  </object>
</property>
```

**JSON:**
```json
{
  "name": "metadata",
  "value": {
    "object": {
      "class": "myapp.models.Metadata",
      "properties": [
        { "name": "version", "type": "int", "value": 1 }
      ]
    }
  }
}
```

### Arrays

**YAML:**
```yaml
properties:
  - name: tags
    value:
      array:
        - fantasy
        - rpg
```

**XML:**
```xml
<property name="tags">
  <array>
    <value value="fantasy" />
    <value value="rpg" />
  </array>
</property>
```

**JSON:**
```json
{ "name": "tags", "value": { "array": ["fantasy", "rpg"] } }
```

### Maps

**YAML:**
```yaml
properties:
  - name: settings
    value:
      map:
        theme: dark
        language: en
```

**XML:**
```xml
<property name="settings">
  <map>
    <value key="theme" value="dark" />
    <value key="language" value="en" />
  </map>
</property>
```

**JSON:**
```json
{ "name": "settings", "value": { "map": { "theme": "dark", "language": "en" } } }
```

## Type Handling Differences

### XML

All XML attribute values are strings. Type inference is performed by `ConverterFactory.guess_type()`:

- Numeric strings (`"42"`, `"3.14"`) -> `int` or `float`
- Boolean strings (`"true"`, `"false"`, `"yes"`, `"no"`) -> `bool`
- Everything else -> `string`

To override, specify `type` explicitly:

```xml
<property name="zip_code" type="str" value="01234" />
```

Without `type="str"`, `"01234"` would be parsed as the integer `1234`.

### JSON and YAML

Native types are preserved directly. JSON/YAML `true` stays `bool`, `42` stays `int`, `3.14` stays `float`. No conversion is needed for primitive types.

Explicit `type` is only needed for non-obvious conversions:

```yaml
properties:
  - name: created_at
    type: datetime
    value: "2024-01-15"
  - name: event_time
    type: timestamp
    value: 1507627800
```

## InMemoryDataSource

The `InMemoryDataSource` accepts `ObjectDefinition` instances programmatically instead of parsing from a file. Useful for testing, dynamic fixture generation, or **code-based fixtures** where complex entities are easier to define in Python than in configuration files.

For a full guide on building code-based fixtures and mixing them with file-based fixtures, see [code-fixtures.md](code-fixtures.md).

```python
from rhapsody.datatools.data_source import InMemoryDataSource
from rhapsody.datatools.models import ObjectDefinition, Property
from rhapsody.datatools.populator.inmemory_populator import InMemoryPopulator

ds = InMemoryDataSource()

obj = ObjectDefinition(
    id="1",
    name="user-test",
    obj_type=User,
    properties={
        "username": Property(name="username", value="testuser"),
        "email": Property(name="email", value="test@example.com"),
    },
)
ds.add(obj)

populator = InMemoryPopulator(data_sources=[ds])
populator.run()

# Access resolved objects
assert len(populator.memory_store) == 1
assert populator.memory_store[0].username == "testuser"
```

## Multiple Data Sources

A populator can have multiple data sources. They are processed in order, but references can resolve across data sources regardless of order (the populator searches all data sources).

```python
from rhapsody.datatools.yaml.data_source import YamlDataSource
from rhapsody.datatools.populator.database_populator import DatabasePopulator

populator = DatabasePopulator(
    adapter=my_adapter,
    data_sources=[
        YamlDataSource(file="data/users.yaml"),        # abstract user objects
        YamlDataSource(file="data/characters.yaml"),    # abstract character objects
        YamlDataSource(file="data/members.yaml"),       # references users + characters
        YamlDataSource(file="data/chronicle.yaml"),     # references users + members
    ],
)
populator.run()
```

### Recommended Load Order

While cross-file references resolve regardless of order, the recommended load order is:

1. **Shared abstract objects** (users, characters) -- objects referenced by many other files
2. **Bridge objects** (members, relationships) -- objects that connect abstract objects
3. **Domain objects** (chronicles, posts, scenes) -- objects with the most references
4. **Detail objects** (acts, actions, handouts) -- leaf objects in the dependency graph

## Custom Data Sources

To create a custom data source, extend `DataSource` or `FileDataSource` and implement:

- `prepare()` -- Parse and index object identifiers
- `handle()` -- Resolve objects and queue for persistence
- `find_object(id)` -- Look up a raw object definition by id or name

```python
from rhapsody.datatools.data_source import FileDataSource

class CustomDataSource(FileDataSource):
    def prepare(self):
        self.data = self._parse()
        for obj in self.data.get("objects", []):
            if "id" in obj:
                self.index(str(obj["id"]).strip().lower())
            if "name" in obj:
                obj_name = str(obj["name"]).strip().lower()
                if not self.contains(obj_name):
                    self.index(obj_name)
        self.is_prepared = True

    def handle(self):
        for obj_data in self.data.get("objects", []):
            parsed = parse_object(obj_data)
            resolved = self.resolve_object_definition(parsed)
            if parsed.id:
                self.cache(parsed.id, resolved)
            if parsed.name:
                self.cache(parsed.name, resolved)
            self.queue(parsed, resolved)
            self.populator.save()

    def find_object(self, id):
        needle = str(id).strip().lower()
        for obj in self.data.get("objects", []):
            if str(obj.get("id", "")).strip().lower() == needle:
                return parse_object(obj)
            if str(obj.get("name", "")).strip().lower() == needle:
                return parse_object(obj)
        return None

    def _parse(self):
        # Your custom parsing logic
        ...
```
