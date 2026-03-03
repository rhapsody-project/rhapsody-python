# Properties

**Properties** define the values assigned to an object's fields. Each property has a `name` that maps to an attribute on the resolved object instance (via `setattr`). The value of a property can come from several sources.

## Property Attributes

| Attribute | Required | Description |
|---|---|---|
| `name` | Yes | The attribute name on the target object |
| `value` | No | A literal value (scalar, embedded object, array, or map) |
| `type` | No | Explicit type for value conversion (e.g. `bool`, `int`, `datetime`) |
| `ref` | No | Reference to another object by its `name` or `id` |
| `query` | No | A query statement to look up a previously persisted object |
| `field` | No | Access a specific field on a referenced/resolved object |

Only one value source should be specified per property. The resolution priority is:

1. If `value` is an embedded `ObjectDefinition` -> resolve the embedded object
2. If `value` is a `Query` -> resolve the query
3. If `ref` is set -> resolve the reference
4. Otherwise -> use the literal `value`

## Compact Syntax (YAML/JSON)

For YAML and JSON, properties support a **compact shorthand** that eliminates
the `name`/`value`/`type` boilerplate for the common case. The property name
becomes the dict key and the value is the dict value:

### Scalar values

```yaml
# Standard (verbose)
properties:
  - name: username
    value: jane_doe
  - name: age
    type: int
    value: 30
  - name: active
    type: bool
    value: true

# Compact (shorthand)
properties:
  - username: jane_doe
  - age: 30
  - active: true

# Concise mapping container
properties:
  username: jane_doe
  age: 30
  active: true
```

Type is inferred from the native YAML/JSON type (`int`, `float`, `bool`, `str`).
Drop `type` unless it's a non-obvious conversion like `datetime` or `timestamp`.

### References

```yaml
# Standard
- name: owner
  ref: user-cobara

# Compact
- owner: {ref: user-cobara}

# Concise mapping container
properties:
  owner:
    ref: user-cobara
```

### Arrays

```yaml
# Standard
- name: members
  type: list
  value:
    array:
      - ref: member-cobara
      - ref: member-swquinn

# Compact (native YAML list)
- members:
    - {ref: member-cobara}
    - {ref: member-swquinn}

# Concise mapping container
properties:
  members:
    - {ref: member-cobara}
    - {ref: member-swquinn}
```

### Embedded objects

```yaml
# Standard
- name: narrative
  value:
    object:
      class: myapp.models.Narrative
      properties:
        - name: text
          value: Hello

# Compact
- narrative:
    object:
      class: myapp.models.Narrative
      properties:
        - text: Hello

# Concise implicit embedded object (no `object:` wrapper)
properties:
  narrative:
    class: myapp.models.Narrative
    text: Hello
```

### When to use standard format

Use the standard `name`/`value`/`type` format when:

- The property name is a **reserved key**: `name`, `value`, `type`, `ref`, `query`, `field`.
  For example, a property literally called "name" must be written as:
  ```yaml
  - name: "name"
    value: Oren Phen
  ```
- An explicit `type` is needed for conversion (e.g. `datetime`, `timestamp`, `text`):
  ```yaml
  - name: created
    type: datetime
    value: 1425650498000
  ```

Standard and compact properties can be freely **mixed** in the same list.
YAML/JSON can also use a mapping-style `properties` container, where each key
is the property name.

## Literal Values

The simplest form: assign a scalar value directly to a property.

### YAML

```yaml
properties:
  - name: username
    value: jane_doe
  - name: email
    value: jane@example.com
  - name: age
    type: int
    value: 30
  - name: active
    type: bool
    value: true
```

### XML

```xml
<property name="username" value="jane_doe" />
<property name="email" value="jane@example.com" />
<property name="age" type="int" value="30" />
<property name="active" type="bool" value="true" />
```

### JSON

```json
[
  { "name": "username", "value": "jane_doe" },
  { "name": "email", "value": "jane@example.com" },
  { "name": "age", "type": "int", "value": 30 },
  { "name": "active", "type": "bool", "value": true }
]
```

### Type Handling in JSON/YAML vs XML

In **JSON and YAML**, native types (booleans, integers, floats) are preserved directly when no explicit `type` is specified. The value `true` stays a Python `bool`, `42` stays an `int`, and `3.14` stays a `float`.

In **XML**, all attribute values are strings. The `ConverterFactory` guesses the type if `type` is not specified, or converts using the specified type.

When an explicit `type` is specified in any format, the value is always converted through `ConverterFactory`.

## Type Conversion

The `type` attribute triggers explicit conversion via `ConverterFactory`:

| Type | Aliases | Example input | Result |
|---|---|---|---|
| `bool` | `boolean` | `"true"`, `"yes"`, `"false"`, `"no"` | `True` / `False` |
| `int` | `integer` | `"42"` | `42` |
| `float` | `double` | `"3.14"` | `3.14` |
| `str` | `string`, `text` | `42` | `"42"` |
| `datetime` | `date` | `"2024-01-15"`, `1507627800` | `datetime` object |
| `timestamp` | -- | `"2024-01-15"` | Unix timestamp integer |
| `none` | `null` | any | `None` |

### DateTime Format

The `datetime` converter accepts:

- ISO 8601 strings: `"2024-01-15T10:30:00"`
- Natural date strings: `"2024-01-15"` (parsed by `arrow`)
- Unix timestamps (as integers or numeric strings): `1507627800`
- Custom formats via the `format` attribute (XML only): `<property name="date" type="datetime" format="YYYY-MM-DD" value="2024-01-15" />`

## Reference Properties

A property can reference another object by its `name` or `id`. The referenced object is resolved and the resulting instance is assigned to the property.

### YAML

```yaml
objects:
  - name: user-jane
    class: myapp.models.User
    properties:
      - name: username
        value: jane_doe

  - name: post-hello
    class: myapp.models.Post
    properties:
      - name: title
        value: "Hello World"
      - name: author
        ref: user-jane
```

### XML

```xml
<object name="user-jane" class="myapp.models.User">
  <property name="username" value="jane_doe" />
</object>

<object name="post-hello" class="myapp.models.Post">
  <property name="title" value="Hello World" />
  <property name="author" ref="user-jane" />
</object>
```

### JSON

```json
{
  "objects": [
    {
      "name": "user-jane",
      "class": "myapp.models.User",
      "properties": [
        { "name": "username", "value": "jane_doe" }
      ]
    },
    {
      "name": "post-hello",
      "class": "myapp.models.Post",
      "properties": [
        { "name": "title", "value": "Hello World" },
        { "name": "author", "ref": "user-jane" }
      ]
    }
  ]
}
```

## Query Properties

A property can look up a previously persisted object using a query. The `query` attribute contains a statement string and the `type` attribute specifies the expected result type.

### YAML

```yaml
properties:
  - name: owner
    query: "{ 'username': 'swquinn' }"
    type: myapp.models.User
```

### XML

```xml
<property name="owner" query="{ 'username': 'swquinn' }" type="myapp.models.User" />
```

### JSON

```json
{ "name": "owner", "query": "{ 'username': 'swquinn' }", "type": "myapp.models.User" }
```

The query is executed by the populator's `query()` method. For `DatabasePopulator`, this delegates to the `DatabaseAdapter.query()` implementation. For `InMemoryPopulator`, the query is matched against pre-registered query results.

See [queries.md](queries.md) for more on how queries work.

## Field Accessor

The `field` attribute allows you to access a specific attribute on a resolved object and use that as the property value, rather than the object itself.

### YAML

```yaml
objects:
  - name: user-jane
    class: myapp.models.User
    properties:
      - name: username
        value: jane_doe
      - name: uuid
        value: "a1b2c3d4"

  - name: audit-entry
    class: myapp.models.AuditEntry
    properties:
      - name: user_uuid
        ref: user-jane
        field: uuid    # resolves user-jane, then accesses .uuid
```

The `Field` object also supports keyed access for dict or list attributes:

```python
# field="data", key="email" -> resolves obj.data["email"]
Field("data", key="email")
```

## Embedded Objects

A property's value can be an entire embedded object definition. The embedded object is resolved inline and the resulting instance is assigned to the property.

### XML (expanded notation)

```xml
<object name="post-hello" class="myapp.models.Post">
  <property name="title" value="Hello World" />
  <property name="metadata">
    <object class="myapp.models.Metadata">
      <property name="created_by" value="system" />
      <property name="version" type="int" value="1" />
    </object>
  </property>
</object>
```

### YAML

```yaml
objects:
  - name: post-hello
    class: myapp.models.Post
    properties:
      - name: title
        value: "Hello World"
      - name: metadata
        value:
          object:
            class: myapp.models.Metadata
            properties:
              - name: created_by
                value: system
              - name: version
                type: int
                value: 1
```

### JSON

```json
{
  "name": "post-hello",
  "class": "myapp.models.Post",
  "properties": [
    { "name": "title", "value": "Hello World" },
    {
      "name": "metadata",
      "value": {
        "object": {
          "class": "myapp.models.Metadata",
          "properties": [
            { "name": "created_by", "value": "system" },
            { "name": "version", "type": "int", "value": 1 }
          ]
        }
      }
    }
  ]
}
```

## Arrays

A property value can be an array of values.

### XML

```xml
<property name="tags">
  <array>
    <value value="fantasy" />
    <value value="rpg" />
    <value value="adventure" />
  </array>
</property>
```

### YAML

```yaml
properties:
  - name: tags
    value:
      array:
        - fantasy
        - rpg
        - adventure
```

### JSON

```json
{ "name": "tags", "value": { "array": ["fantasy", "rpg", "adventure"] } }
```

Arrays can also contain embedded objects:

```yaml
properties:
  - name: items
    value:
      array:
        - object:
            class: myapp.models.Item
            properties:
              - name: item_name
                value: Sword
```

## Maps

A property value can be a key-value map (dictionary).

### XML

```xml
<property name="settings">
  <map>
    <value key="theme" value="dark" />
    <value key="language" value="en" />
  </map>
</property>
```

### YAML

```yaml
properties:
  - name: settings
    value:
      map:
        theme: dark
        language: en
```

### JSON

```json
{ "name": "settings", "value": { "map": { "theme": "dark", "language": "en" } } }
```
