# References

**References** allow one object to point to another, creating relationships in the object graph. When a property or object definition uses `ref`, the framework resolves the target object and returns the instantiated result.

## How References Work

A `ref` is a string key that identifies another object definition. The key can match either the target object's `name` or its `id`.

```yaml
# The target object
objects:
  - id: "536cc7a991a4cba81500004f"
    name: user-swquinn
    class: myapp.models.User
    properties:
      - name: handle
        value: swquinn

  # Reference by name (preferred for readability)
  - name: post-hello
    class: myapp.models.Post
    properties:
      - name: author
        ref: user-swquinn

  # Reference by id (also valid)
  - name: post-goodbye
    class: myapp.models.Post
    properties:
      - name: author
        ref: "536cc7a991a4cba81500004f"
```

Both `ref: user-swquinn` and `ref: 536cc7a991a4cba81500004f` resolve to the same user object.

## Reference Resolution Algorithm

When the framework encounters a `ref`, it follows this resolution path:

```
ref: "user-swquinn"
    |
    v
1. Check in_flight dict     -- Is this object currently being resolved?
    |                          (prevents infinite recursion)
    | not found
    v
2. Check current DataSource -- Does this data source contain the key?
    |                          (check known_object_ids index)
    | not found
    v
3. Check other DataSources  -- Ask the populator to search all data sources
    |                          (populator.lookup)
    | not found
    v
4. Raise TypeError           -- "Unable to find reference: user-swquinn"
```

### Step-by-step

1. **In-flight check** (`is_in_flight`): If the object is currently being resolved (i.e. we're in the middle of resolving it and encountered a circular reference), the partially-constructed instance from `populator.in_flight` is returned. This prevents infinite recursion.

2. **Local data source check** (`get_reference` / `get_object_definition_reference`): The current data source checks its `known_object_ids` index. If found, `find_object()` retrieves the raw definition and parses it into an `ObjectDefinition`.

3. **Cross-data-source lookup** (`populator.lookup`): The populator iterates through all registered data sources, preparing any that haven't been prepared yet, and checks each one for the key. The first match is returned.

4. **Error**: If no data source contains the reference, a `TypeError` is raised.

## Cross-File References

References work across files. When multiple data sources are registered with the same populator, a reference in one file can resolve to an object defined in another file.

```python
from rhapsody.datatools.yaml.data_source import YamlDataSource
from rhapsody.datatools.populator.database_populator import DatabasePopulator

# users.yaml defines user-swquinn
users_ds = YamlDataSource(file="data/users.yaml")

# posts.yaml references user-swquinn via ref
posts_ds = YamlDataSource(file="data/posts.yaml")

populator = DatabasePopulator(
    adapter=my_adapter,
    data_sources=[users_ds, posts_ds]
)
populator.run()
```

**`data/users.yaml`:**
```yaml
objects:
  - name: user-swquinn
    class: myapp.models.User
    abstract: true
    properties:
      - name: handle
        value: swquinn
```

**`data/posts.yaml`:**
```yaml
objects:
  - name: post-hello
    class: myapp.models.Post
    properties:
      - name: title
        value: "Hello World"
      - name: author
        ref: user-swquinn    # resolved from users.yaml
```

### Load Order Matters

Data sources are processed in the order they are added to the populator. However, for **reference resolution**, the populator searches all data sources regardless of order. If a data source hasn't been prepared yet when a reference lookup occurs, it is prepared on-demand.

That said, the practical load order still matters because objects are resolved and persisted as they are encountered. If `posts.yaml` is processed first and references `user-swquinn`, the framework will prepare `users.yaml` on-demand to find the definition. But the user object from `users.yaml` won't have been resolved/persisted yet -- it will be resolved inline during the reference resolution.

**Recommended load order:**
1. Shared/abstract objects first (e.g. users, characters)
2. Dependent objects second (e.g. members, posts)
3. Objects with the most references last (e.g. scenes, acts)

## Circular References

The framework handles circular references using an `in_flight` dictionary. When an object begins resolution, its partially-constructed instance is added to `in_flight` (keyed by both `id` and `name`). If a circular reference is encountered, the in-flight instance is returned instead of re-resolving.

```yaml
objects:
  - name: user-a
    class: myapp.models.User
    properties:
      - name: username
        value: alice
      - name: best_friend
        ref: user-b          # -> starts resolving user-b

  - name: user-b
    class: myapp.models.User
    properties:
      - name: username
        value: bob
      - name: best_friend
        ref: user-a          # -> user-a is in_flight, returns partial instance
```

**Important:** The in-flight instance is a partially-constructed object. Properties that haven't been resolved yet will still have their default values. This is the expected behavior for circular references -- the cycle must break somewhere.

After resolution completes, the in-flight entry is removed.

## Reference Object Definitions

An object definition with `ref` instead of `class` acts as a symbolic link. It resolves to the referenced object:

```yaml
objects:
  - name: user-jane
    class: myapp.models.User
    properties:
      - name: username
        value: jane_doe

  # Symbolic link -- resolves to the same instance as user-jane
  - name: current-user
    ref: user-jane
```

This is different from a property `ref`. An object-level `ref` means "this entire object definition is just an alias for another object." A property-level `ref` means "this property's value should be the resolved instance of another object."

## Caching

Resolved objects are cached in the populator's shared `Cache` instance. The cache is keyed by both `id` and `name` (if present), so subsequent references to the same object return the cached instance without re-resolving.

```
First resolution of user-swquinn:
  1. Parse ObjectDefinition
  2. Instantiate User()
  3. Resolve properties
  4. Cache by id: cache["536cc7a991a4cba81500004f"] = instance
  5. Cache by name: cache["user-swquinn"] = instance

Second reference to user-swquinn:
  1. Check cache["user-swquinn"] -> hit, return cached instance
```

The cache is shared across all data sources in a populator. This means an object resolved from `users.yaml` is immediately available to `posts.yaml` without re-resolution.

## Name vs ID for References

| Aspect | `name` | `id` |
|---|---|---|
| Purpose | Human-readable reference key | Canonical persistence identifier |
| Example | `user-swquinn` | `536cc7a991a4cba81500004f` |
| Use in `ref` | `ref: user-swquinn` | `ref: 536cc7a991a4cba81500004f` |
| Readability | High | Low |
| Debugging | Easy to trace | Requires lookup |

**Recommendation:** Use `name` for references in fixture files. Reserve `id` for setting the actual database identifier when needed.

## Common Patterns

### Cross-Service References with Abstract Objects

When services have separate databases, define referenced objects as `abstract` in a shared file:

```yaml
# users.yaml -- loaded by all services
objects:
  - id: "536cc7a991a4cba81500004f"
    name: user-swquinn
    class: identity.models.User
    abstract: true    # never persisted in this service
    properties:
      - name: handle
        value: swquinn
```

### Reference Chains

References can chain through multiple objects:

```yaml
objects:
  - name: user-jane
    class: myapp.models.User
    properties:
      - name: username
        value: jane_doe

  - name: profile-jane
    class: myapp.models.Profile
    properties:
      - name: user
        ref: user-jane
      - name: bio
        value: "Hello, I'm Jane!"

  - name: post-hello
    class: myapp.models.Post
    properties:
      - name: author_profile
        ref: profile-jane    # resolves profile, which resolves user
```
