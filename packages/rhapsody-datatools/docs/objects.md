# Object Definitions

An **object definition** describes a typed object to be instantiated and populated with properties. Object definitions are the core building block of data fixture files.

## Attributes

| Attribute | Required | Description |
|---|---|---|
| `class` | Yes* | Fully qualified Python class name (e.g. `myapp.models.User`) |
| `id` | No | Canonical identifier for the object (e.g. a database ID, MongoDB ObjectId) |
| `name` | No | Human-readable reference key (e.g. `user-jane`). Used for `ref:` lookups |
| `ref` | Yes* | Reference to another object definition (mutually exclusive with `class`) |
| `parent` | No | Reference to a parent object to inherit properties from (mutually exclusive with `ref`) |
| `abstract` | No | If `true`, the object is cached but never persisted. Default: `false` |
| `transient` | No | If `true`, the object is never persisted. Default: `false` |

\* An object must have either `class` or `ref`, but not both.

## Identification: `id` vs `name`

Objects can be identified by two keys:

- **`id`** -- The canonical identifier, typically the database primary key or a MongoDB ObjectId. Used when you need to set the actual persistence-layer ID.
- **`name`** -- A human-readable reference key. Makes fixture files easier to read and debug.

Both `id` and `name` are indexed during the `prepare` phase and can be used as the target of a `ref`. An object can have both, one, or neither.

### YAML

```yaml
objects:
  - id: "536cc7a991a4cba81500004f"
    name: user-swquinn
    class: myapp.models.User
    properties:
      - name: handle
        value: swquinn
```

### XML

```xml
<object id="536cc7a991a4cba81500004f" name="user-swquinn" class="myapp.models.User">
  <property name="handle" value="swquinn" />
</object>
```

### JSON

```json
{
  "id": "536cc7a991a4cba81500004f",
  "name": "user-swquinn",
  "class": "myapp.models.User",
  "properties": [
    { "name": "handle", "value": "swquinn" }
  ]
}
```

## Abstract Objects

Abstract objects are resolved and cached but **never persisted** to the database. They are useful for cross-service references -- objects that exist in another service's database but need to be referenced in fixtures.

### YAML

```yaml
objects:
  # This user lives in the identity service database.
  # We define it as abstract so we can reference it, but we
  # don't try to insert it into the current service's database.
  - id: "536cc7a991a4cba81500004f"
    name: user-swquinn
    class: myapp.models.User
    abstract: true
    properties:
      - name: handle
        value: swquinn
```

### XML

```xml
<object id="536cc7a991a4cba81500004f" name="user-swquinn"
        class="myapp.models.User" abstract="true">
  <property name="handle" value="swquinn" />
</object>
```

### JSON

```json
{
  "id": "536cc7a991a4cba81500004f",
  "name": "user-swquinn",
  "class": "myapp.models.User",
  "abstract": true,
  "properties": [
    { "name": "handle", "value": "swquinn" }
  ]
}
```

## Transient Objects

Transient objects behave like abstract objects -- they are never persisted. The distinction is semantic: `abstract` is used for objects that represent real entities in other systems, while `transient` is used for temporary or helper objects.

## Parent Inheritance

An object can inherit properties from a parent object using the `parent` attribute. The parent is resolved first, and its properties are applied to the child instance before the child's own properties are set. Child properties override parent properties.

**Important:** `parent` and `ref` are mutually exclusive. An object cannot have both.

### YAML

```yaml
objects:
  - name: base-character
    class: myapp.models.Character
    abstract: true
    properties:
      - name: level
        type: int
        value: 1
      - name: hit_points
        type: int
        value: 10

  - name: character-hero
    class: myapp.models.Character
    parent: base-character
    properties:
      - name: character_name
        value: "Hero McHeroface"
      - name: level
        type: int
        value: 5   # overrides parent's level=1
```

### XML

```xml
<object name="base-character" class="myapp.models.Character" abstract="true">
  <property name="level" type="int" value="1" />
  <property name="hit_points" type="int" value="10" />
</object>

<object name="character-hero" class="myapp.models.Character" parent="base-character">
  <property name="character_name" value="Hero McHeroface" />
  <property name="level" type="int" value="5" />
</object>
```

## Reference Objects

When an object has `ref` instead of `class`, it acts as a symbolic link to another object definition. The referenced object is resolved and returned in its place.

### YAML

```yaml
objects:
  - name: user-jane
    class: myapp.models.User
    properties:
      - name: username
        value: jane_doe

  # This is a symbolic link to user-jane
  - name: current-user
    ref: user-jane
```

### XML

```xml
<object name="user-jane" class="myapp.models.User">
  <property name="username" value="jane_doe" />
</object>

<object name="current-user" ref="user-jane" />
```

## Resolution Lifecycle

When a data source processes an object definition, the following steps occur:

1. **Cache check** -- If the object is already cached (by `id` or `name`), the cached instance is returned.
2. **In-flight check** -- If the object is currently being resolved (circular reference), the in-flight instance is returned.
3. **Type resolution** -- The `class` string is imported and instantiated.
4. **Reference resolution** -- If `ref` is set, the referenced object is resolved and returned.
5. **Parent inheritance** -- If `parent` is set, the parent is resolved and its properties are copied to the child instance.
6. **Property resolution** -- Each property is resolved (values, refs, queries) and applied to the instance via `setattr`.
7. **Caching** -- The resolved instance is cached by both `id` and `name` (if present).
8. **Queueing** -- The object definition and instance are queued for persistence (unless abstract or transient).
