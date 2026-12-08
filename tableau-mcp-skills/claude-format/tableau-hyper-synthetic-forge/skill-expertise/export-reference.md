# Export Reference

Hyper export code, type mapping, verification, and publishing steps used in Phase 6. Tested with pantab 5.2.2.

## Table naming

Tableau's own extracts keep tables in a schema named `Extract` (case-sensitive): one table is `Extract.Extract`, several tables are `Extract.<Table Name>`. In pantab 5.x a plain string table name goes to the `public` schema instead, so always pass a `(schema, table)` tuple. Tuples work without installing `tableauhyperapi`.

## Write

```python
import pantab as pt
import pandas as pd

# Single table -> Extract.Extract
pt.frame_to_hyper(
    df,
    "output.hyper",
    table=("Extract", "Extract"),
    not_null_columns={"Order ID"},      # IDs and other required fields
)

# Multiple tables -> Extract.<Table>
pt.frames_to_hyper(
    {("Extract", "Orders"): df_orders, ("Extract", "Returns"): df_returns},
    "output.hyper",
    not_null_columns={"Order ID"},
)

# Spatial columns as WKT strings, e.g. "point(-122.33 47.64)"
# pt.frame_to_hyper(df, "output.hyper", table=("Extract", "Extract"), geo_columns={"Location"})

# Large data (about 1M+ rows): write the first chunk, then append the rest
# pt.frame_to_hyper(chunk, "output.hyper", table=("Extract", "Extract"), table_mode="a")
```

Columns are nullable unless listed in `not_null_columns`. A float32 column needs `process_params={"default_database_version": "4"}`; use float64 to avoid this.

## Verify before delivering

```python
tables = pt.frames_from_hyper("output.hyper")
for key, frame in tables.items():
    print(key, len(frame))
# Expect keys like ('Extract', 'Extract') or ('Extract', 'Orders') and the generated row counts.
```

If a key shows the `public` schema or a row count is wrong, rewrite with tuple keys and verify again. Never present a file that hasn't been read back.

## Type mapping

| Python / pandas type | Hyper type |
|---|---|
| str / object of str | TEXT |
| int64 | BIG_INT |
| int32 | INT |
| float64 | DOUBLE |
| datetime.date (convert datetime64 with `.dt.date`) | DATE |
| datetime64 / datetime | TIMESTAMP |
| bool | BOOL |
| WKT strings in `geo_columns` | GEOGRAPHY |

## Fallbacks

- pantab not installed: `pip install pantab --break-system-packages`, then retry.
- Install fails: use `tableauhyperapi` directly (create the `Extract` schema, define a `TableDefinition`, and insert with `Inserter`), or deliver CSV and tell the user to connect it in Tableau Desktop and create an extract (Data > Extract Data).

## Publishing

This MCP has no datasource publish tool. Tell the user how to publish:
- **Tableau Desktop:** open the .hyper file, then Server > Publish Data Source.
- **tabcmd:** sign in first (`tabcmd login`, with a personal access token on Tableau Cloud), then `tabcmd publish "output.hyper" --project "<Project>"`; add `-o` to overwrite an existing data source. tabcmd 2.0 works with Tableau Cloud.
- **REST API or Tableau Server Client (Python):** publish the .hyper as a data source (initiate upload, append, commit for large files).
