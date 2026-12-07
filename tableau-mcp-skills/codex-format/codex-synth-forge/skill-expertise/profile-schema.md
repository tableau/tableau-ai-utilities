# Synthetic Forge profile schema

Read this reference when creating, reviewing, or repairing a generation profile.

## Root object

```json
{
  "version": "1.0",
  "tables": [],
  "relationships": [],
  "privacy": {
    "forbidden_values_sha256": []
  }
}
```

- `version` must be `"1.0"`.
- `tables` must contain at least one table.
- `relationships` is optional. The generator topologically orders parent tables before children and rejects cycles.
- `privacy.forbidden_values_sha256` may contain lowercase SHA-256 hashes of source values that must never appear in output.
- Keys named `source_values`, `raw_values`, or `sample_values` are rejected anywhere in the document.

## Tables and fields

```json
{
  "name": "customers",
  "rows": 1000,
  "fields": [
    {
      "name": "customer_id",
      "type": "id",
      "unique": true,
      "generator": {"kind": "sequence", "prefix": "CUS-", "start": 1, "width": 6}
    },
    {
      "name": "segment",
      "type": "string",
      "generator": {
        "kind": "categorical",
        "values": [
          {"value": "Consumer", "weight": 0.65},
          {"value": "Business", "weight": 0.35}
        ]
      }
    }
  ]
}
```

Table names and field names must begin with an ASCII letter or underscore, followed by letters, digits, spaces, underscores, or hyphens; the maximum length is 64 characters. Names must be unique ignoring case within their scope, and normalized table filenames must not collide. Relationship references use exact spelling. Table filename stems `manifest`, `validation`, and `genlog`, plus Windows device names, are reserved and rejected during profile validation to prevent data/control-file collisions. `rows` must be a positive integer. Supported types are:

- `string`
- `integer`
- `float`
- `boolean`
- `date`
- `datetime`
- `id`

Common field options:

- `nullable_rate`: number from `0` through `1`; the generator creates exactly `round(rows × nullable_rate)` nulls.
- `unique`: a JSON boolean requiring non-null values to be unique. Use `sequence`, `uuid`, `synthetic_name`, or `synthetic_email`; other generators are rejected when more than one non-null value is requested.
- `decimals`: decimal places for numeric output; defaults to `0` for integers and `2` for floats.
- `validation.mean_tolerance`: optional finite non-negative fractional tolerance for a generator with a declared nonzero `mean`.

## Generators

| Kind | Compatible types | Required or useful parameters |
| --- | --- | --- |
| `sequence` | id, string, integer | `start`, `prefix`, `width` |
| `uuid` | id, string | none |
| `categorical` | any scalar type | non-empty `values`; entries may be scalars or `{value, weight}` |
| `integer_uniform` | integer | integer `min`, `max` |
| `uniform` | float, integer | numeric `min`, `max` |
| `normal` | float, integer | numeric `mean`, positive `stddev`; optional `min`, `max` |
| `lognormal` | float | positive arithmetic `mean`, positive `sigma`; optional `min`, `max` |
| `boolean` | boolean | `probability_true` from 0 through 1 |
| `date_range` | date | ISO dates `start`, `end` |
| `datetime_range` | datetime | ISO datetimes `start`, `end` |
| `synthetic_name` | string | optional `prefix`; produces tokens such as `Person-000123` |
| `synthetic_email` | string | optional `domain`; defaults to reserved `example.invalid` |
| `constant` | any | `value` |

When `generator` is omitted, Synthetic Forge chooses a privacy-safe type default. Defaults are intentionally generic, not statistically calibrated.

Date and datetime bounds are inclusive. Datetime endpoints must both include timezone offsets or both omit them. Generated timestamps use whole-second offsets from `start`. Normal and lognormal bounds clip values before rounding; clipping can shift the observed mean. Categorical weights are sampling weights, not guaranteed output proportions. Validation checks bounds, categorical membership, and constant equality, plus `mean_tolerance` when supplied; it does not test distribution fit or cross-field correlation.

CSV uses `\N` for null and escapes string values beginning with a backslash, so an empty string remains distinct from null. SQLite uses `INTEGER`, `REAL`, or `TEXT` affinity based on the declared field type.

## Relationships

```json
{
  "parent_table": "customers",
  "parent_field": "customer_id",
  "child_table": "orders",
  "child_field": "customer_id"
}
```

The parent field must guarantee unique, non-null keys. Parent and child types must match, except that `id` and `string` are interoperable. A child field governed by a relationship is sampled from generated parent keys; its ordinary generator is ignored. `nullable_rate` may still introduce optional foreign keys. Relationship-generated child fields cannot guarantee uniqueness when more than one non-null child row is requested.

Parent fields must set `nullable_rate` to zero (the default). The child's ordinary generator must still be a valid declaration, but its generator-specific bounds, categories, constant, and mean checks do not apply; foreign-key membership takes precedence. Self-references, cyclic relationships, and composite keys are unsupported. SQLite exports validate relationships in the CLI; they do not declare database foreign-key constraints.

## Scale and reproducibility

Verified fixture: 5,000 customers with three fields and 25,000 related orders with four fields (30,000 rows, 115,000 cells), seed 42, on Windows with Python 3.12.16. CSV, JSON, and SQLite generation and complete read-back validation passed. This is a tested example, not a maximum supported size or a performance guarantee; peak memory was not measured.

The engine materializes tables and reads them back into memory. `profile-check` reports total rows and cells, plus a rough 256-bytes-per-cell memory planning estimate. This estimate is not a measured peak or an upper bound; long strings, row dictionaries, and export buffers can use more. It does not estimate disk usage. Use a smaller representative pilot for substantially larger or wider requests and retain the requested final sizes unless the user changes them.

Determinism applies to the normalized profile, seed, engine version, output format, and compatible Python/runtime behavior. The fingerprint includes the engine version but not the Python or SQLite version; do not promise byte-identical exports across different runtime versions. The test suite verifies byte-identical fresh runs and safe reuse in all three formats on the current runtime.

The manifest requires exactly the expected data files plus `profile.normalized.json` and `GENLOG.md`, with no missing, duplicate, or unexpected entries. `validation.json` is compared with a fresh validation result instead of self-hashing. The manifest does not hash itself. These checks detect inconsistent artifacts, not coordinated malicious rewriting of all artifacts. Version 2.1.0 does not reuse older-engine runs.

## Example multi-table profile

```json
{
  "version": "1.0",
  "tables": [
    {
      "name": "customers",
      "rows": 100,
      "fields": [
        {"name": "customer_id", "type": "id", "unique": true,
         "generator": {"kind": "sequence", "prefix": "CUS-", "width": 5}},
        {"name": "email", "type": "string", "unique": true,
         "generator": {"kind": "synthetic_email"}}
      ]
    },
    {
      "name": "orders",
      "rows": 500,
      "fields": [
        {"name": "order_id", "type": "id", "unique": true,
         "generator": {"kind": "sequence", "prefix": "ORD-", "width": 6}},
        {"name": "customer_id", "type": "id"},
        {"name": "amount", "type": "float", "decimals": 2,
         "generator": {"kind": "lognormal", "mean": 85, "sigma": 0.8, "min": 1, "max": 1000},
         "validation": {"mean_tolerance": 0.2}},
        {"name": "ordered_on", "type": "date",
         "generator": {"kind": "date_range", "start": "2025-01-01", "end": "2025-12-31"}}
      ]
    }
  ],
  "relationships": [
    {"parent_table": "customers", "parent_field": "customer_id",
     "child_table": "orders", "child_field": "customer_id"}
  ],
  "privacy": {"forbidden_values_sha256": []}
}
```
