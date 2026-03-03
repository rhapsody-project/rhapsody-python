# Queries

**Queries** look up previously persisted objects from the persistence layer. They are useful when you need to reference objects that were inserted by a different populator, a different service, or a migration -- objects that are not defined in the current set of fixture files.

## Query Attributes

| Attribute | Required | Description |
|---|---|---|
| `id` | No | A name that identifies this query. The result is cached under this name |
| `statement` | Yes | The query expression (SQL, MongoDB filter, etc.) |
| `type` | Yes | Fully qualified class name of the expected result type |

## Where Queries Appear

Queries can appear in two places:

1. **Top-level queries** -- Defined alongside objects in the fixture file's `queries` list. These are executed during the `handle` phase before objects are processed. The results are cached by the query's `id` (name) and can be referenced later.

2. **Property-level queries** -- Defined inline on a property using the `query` and `type` attributes. These are executed when the property is resolved.

## Top-Level Queries

Top-level queries are defined in the `queries` section of a fixture file. They run before objects are resolved, making their results available for reference.

### YAML

```yaml
queries:
  - id: user-swquinn
    statement: "{ 'username': 'swquinn' }"
    type: myapp.models.User

objects:
  - name: post-hello
    class: myapp.models.Post
    properties:
      - name: title
        value: "Hello World"
      - name: author
        ref: user-swquinn    # references the cached query result
```

### XML

```xml
<data>
  <query id="user-swquinn"
         statement="{ 'username': 'swquinn' }"
         type="myapp.models.User" />

  <object name="post-hello" class="myapp.models.Post">
    <property name="title" value="Hello World" />
    <property name="author" ref="user-swquinn" />
  </object>
</data>
```

### JSON

```json
{
  "queries": [
    {
      "id": "user-swquinn",
      "statement": "{ 'username': 'swquinn' }",
      "type": "myapp.models.User"
    }
  ],
  "objects": [
    {
      "name": "post-hello",
      "class": "myapp.models.Post",
      "properties": [
        { "name": "title", "value": "Hello World" },
        { "name": "author", "ref": "user-swquinn" }
      ]
    }
  ]
}
```

### How It Works

1. The data source calls `parse_query()` to create a `Query` instance from the raw data.
2. The data source calls `self.query(query)`, which delegates to `populator.query(query)`.
3. The populator executes the query through its adapter (e.g. database query).
4. If the query has a `name` (from the `id` attribute), the result is cached under that name.
5. Later, `ref: user-swquinn` resolves to the cached query result.

## Property-Level Queries

A property can use the `query` attribute to look up an object inline, without a top-level query definition.

### YAML

```yaml
objects:
  - name: post-hello
    class: myapp.models.Post
    properties:
      - name: title
        value: "Hello World"
      - name: author
        query: "{ 'username': 'swquinn' }"
        type: myapp.models.User
```

### XML

```xml
<object name="post-hello" class="myapp.models.Post">
  <property name="title" value="Hello World" />
  <property name="author" query="{ 'username': 'swquinn' }" type="myapp.models.User" />
</object>
```

### JSON

```json
{
  "name": "post-hello",
  "class": "myapp.models.Post",
  "properties": [
    { "name": "title", "value": "Hello World" },
    { "name": "author", "query": "{ 'username': 'swquinn' }", "type": "myapp.models.User" }
  ]
}
```

### How It Works

1. During property resolution, the data source detects that the property has a `query` attribute.
2. A `Query` instance is created with the `statement` and `result_type` from the property.
3. The query is executed through `resolve_property_query()` -> `populator.query()`.
4. The result is assigned as the property value.

## Query Statement Formats

The `statement` attribute is a string passed directly to the populator's query adapter. The format depends on the persistence backend:

### SQL (SQLAlchemy)

```yaml
queries:
  - id: admin-user
    statement: "SELECT * FROM users WHERE role = 'admin' LIMIT 1"
    type: myapp.models.User
```

### MongoDB Filter

```yaml
queries:
  - id: user-swquinn
    statement: "{ 'username': 'swquinn' }"
    type: myapp.models.User
```

The statement format is entirely determined by the `DatabaseAdapter.query()` implementation. The framework does not interpret the statement itself -- it simply passes it through.

## Query Execution by Populator Type

| Populator | Behavior |
|---|---|
| `DatabasePopulator` | Delegates to `DatabaseAdapter.query(query)`. The adapter is responsible for parsing the statement and executing it against the database |
| `InMemoryPopulator` | Matches the query statement against a dict of pre-registered `{ statement: result }` pairs. Useful for testing |
| `NoopPopulator` | Always returns `None` |

### InMemoryPopulator Query Setup

For testing, pre-register query results:

```python
from rhapsody.datatools.populator.inmemory_populator import InMemoryPopulator

populator = InMemoryPopulator()

# Pre-register query results for testing
mock_user = User(username="swquinn")
populator.queries["{ 'username': 'swquinn' }"] = mock_user
```

## Queries vs References

| Feature | Query | Reference |
|---|---|---|
| Source | Persistence layer (database) | Object definition cache (in-memory) |
| When to use | Object was persisted by another populator or service | Object is defined in the current fixture files |
| Performance | Requires database round-trip | In-memory lookup |
| Caching | Result cached by query `id` if provided | Object cached by `id` and `name` |

**Rule of thumb:** Use `ref` when the object is defined in your fixture files. Use `query` when the object already exists in the database from a previous migration, seed, or another service.

## Queries vs Abstract Objects

An alternative to queries for cross-service references is to use **abstract objects**. Abstract objects define the reference inline in the fixture file rather than querying the database. This avoids database round-trips and makes fixtures self-contained.

```yaml
# Query approach: requires the user to exist in the database
queries:
  - id: user-swquinn
    statement: "{ 'username': 'swquinn' }"
    type: myapp.models.User

# Abstract object approach: self-contained, no database needed
objects:
  - id: "536cc7a991a4cba81500004f"
    name: user-swquinn
    class: myapp.models.User
    abstract: true
    properties:
      - name: handle
        value: swquinn
```

Both approaches let you use `ref: user-swquinn` in subsequent objects. Abstract objects are preferred when the fixture should be self-contained. Queries are necessary when you need actual data from the database (e.g. auto-generated IDs, computed fields).
