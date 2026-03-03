# YAML/JSON Normalization Contract

This document captures:

1. The verified baseline behavior (Step 1)
2. Ambiguities and counterexamples (Step 2)
3. The target normalization contract (Step 3)

All baseline statements were validated against both source code and tests.

## 1. Baseline Behavior Matrix (Verified)

### Object definitions

| Format | Accepted object shape | Verified by |
|---|---|---|
| XML | Verbose `<object ...>` with nested `<property ...>` | `xml/parser.py`, `xml/test/test_object_definition_parser.py`, `xml/test/test_parser_functions.py` |
| YAML/JSON | Object dict with `class` or `ref`; `properties` must be a list | `schemas/data.py`, `dict_parser.py`, `test/test_dict_parser.py` |

### Property containers

| Format | Accepted `properties` container | Verified by |
|---|---|---|
| XML | Repeated `<property>` elements | `xml/parser.py:parse_properties` |
| YAML/JSON | List only | `schemas/data.py:ObjectSchema.properties`, `dict_parser.py:parse_properties` |

### Property syntax (YAML/JSON)

| Variant | Accepted today | Notes |
|---|---|---|
| Standard | `{"name": "...", "value": ...}` | Yes |
| Shorthand scalar | `{"title": "Hello"}` | Yes, only one non-reserved key |
| Shorthand ref | `{"owner": {"ref": "user-x"}}` | Yes |
| Shorthand list | `{"tags": ["a", "b"]}` | Yes, wrapped as `value.array` |
| Shorthand embedded wrapper | `{"meta": {"object": {...}}}` | Yes |

### Embedded object recognition (YAML/JSON)

| Input shape | Parsed as embedded object today |
|---|---|
| `{"value": {"object": {...}}}` | Yes |
| `{"value": {"class": "...", ...}}` | No (treated as plain dict) |
| Array item `{"object": {...}}` | Yes |
| Array item `{"class": "...", ...}` | No (treated as plain dict) |
| Map value `{"object": {...}}` | Yes |
| Map value `{"class": "...", ...}` | No (treated as plain dict) |

### Runtime application behavior

| Stage | Behavior today |
|---|---|
| Resolve object | Instantiate class, resolve refs/queries/parents/properties |
| Apply properties | `setattr(instance, prop_name, prop_value)` |
| Error shape | Errors bubble from lower layers; context is limited |

## 2. Ambiguity and Counterexample Catalog

### A. `properties` as mapping

Example:

```yaml
properties:
  name: Jane
  age: 30
```

Current behavior: rejected (`properties` expects list).

Decision: accept for YAML/JSON and normalize to canonical list of property dicts.

### B. Implicit nested objects without `object:` wrapper

Example:

```yaml
address:
  class: myapp.Address
  city: Cambridge
```

Current behavior: accepted structurally but interpreted as plain dict (not object definition).

Decision: in YAML/JSON normalization, treat dicts with object markers (`class` or `ref`) as embedded object definitions.

### C. Arrays with implicit object items

Example:

```yaml
comments:
  - class: myapp.Comment
    text: Hello
```

Current behavior: list of plain dicts.

Decision: in YAML/JSON normalization, treat array items with object markers as embedded objects.

### D. Reserved keys as literal property names

Example (mapping form):

```yaml
properties:
  name: "Display Name"
```

Ambiguity: in list shorthand, reserved keys are interpreted as schema keys. In mapping form, key should be the property name.

Decision: for mapping-style `properties`, top-level key is always property name, including reserved words.

### E. Descriptor vs literal-map ambiguity

Example:

```yaml
properties:
  created:
    type: datetime
    value: 1176747840000
```

Decision: if property value dict contains any property-schema key (`value`, `type`, `ref`, `query`, `field`, `name`), treat it as a property descriptor for that property name; otherwise treat as literal map or implicit object.

### F. Object metadata vs inline property keys

Example:

```yaml
- class: myapp.Comment
  id: c-1
  text: Hello
```

Decision: object-level keys (`id`, `name`, `class`, `ref`, `parent`, `abstract`, `transient`, `properties`) remain object metadata. Remaining keys are normalized into object `properties`.

## 3. Target Normalization Contract

This contract applies to YAML/JSON dict-based parsing only. XML remains unchanged and explicit.

### 3.1 Canonical internal target

YAML/JSON inputs normalize to existing canonical dict-parser expectations:

- object: `{id?, name?, class|ref, parent?, abstract?, transient?, properties: [PropertySchema-like dicts]}`
- property: `{name, value?|ref?|query?|field?, type?}`
- embedded object value: `{object: <normalized object dict>}`
- embedded array value: `{array: [...]}`
- embedded map value: `{map: {...}}`

### 3.2 Accepted `properties` containers (YAML/JSON)

- List form (existing): still supported.
- Mapping form (new): supported and normalized.

### 3.3 Mapping-form property normalization

For:

```yaml
properties:
  <prop_name>: <prop_value>
```

Normalization rules:

1. If `<prop_value>` is scalar -> `{name: <prop_name>, value: <scalar>}`
2. If `<prop_value>` is list -> `{name: <prop_name>, value: {array: <list>}}`
3. If `<prop_value>` is dict and has property-schema keys -> descriptor merge with enforced `name=<prop_name>`
4. If `<prop_value>` is dict and looks like object definition (`class` or `ref`) -> `{name: <prop_name>, value: {object: <normalized object>}}`
5. Otherwise dict is literal map -> `{name: <prop_name>, value: {map: <dict>}}`

### 3.4 Implicit object normalization (YAML/JSON)

Any dict that includes `class` or `ref` is treated as object-definition-shaped.

If such dict also contains non-object keys, those are normalized into `properties`.

Example:

```yaml
class: myapp.Comment
text: Hello
author: {ref: user-jane}
```

normalizes to:

```yaml
class: myapp.Comment
properties:
  - text: Hello
  - author: {ref: user-jane}
```

### 3.5 Backward compatibility requirements

- Existing verbose YAML/JSON fixtures must continue to pass unchanged.
- Existing list shorthand fixtures must continue to pass unchanged.
- XML parsing behavior and syntax remain unchanged.

### 3.6 Rejected or explicit-error cases

- If property mapping descriptor sets a conflicting `name` (different from mapping key), raise a clear error.
- Invalid `properties` container types still error with actionable message.

## 4. Error and Logging Contract

### 4.1 Stages

Errors should identify the stage that failed:

1. `normalize` (YAML/JSON shape -> canonical DSL shape)
2. `parse` (schema/model validation)
3. `resolve` (refs/queries/embedded object resolution)
4. `apply` (setting resolved properties on instantiated runtime objects)

### 4.2 Error message requirements

All raised messages in normalize/resolve/apply paths should include:

- object context: `id`, `name`, and class when available
- property context when applicable
- a short actionable hint

### 4.3 Logging fields and levels

At `DEBUG`:

- property-resolution start/end with object+property context
- normalization choices that may surprise users (e.g. implicit object detection)

At `ERROR`:

- normalization conflicts (e.g. mapping key/name mismatch)
- resolve failures per property
- property application failures (`setattr`)

### 4.4 Wrapping strategy

- Preserve original exception chaining with `raise ... from exc`
- Wrap low-context exceptions into higher-context runtime errors in:
  - property resolution loop
  - property application loop
  - normalization conflict checks
