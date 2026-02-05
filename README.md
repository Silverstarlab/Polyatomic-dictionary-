# polyatomicdb

A lightweight, **offline-first** Python library that ships with a unified SQLite database of **organic** and **inorganic**
polyatomic molecules. The client supports fast lookup/search and will compute **molar mass** on-the-fly when missing.

## Install (local)

```bash
pip install -e .
```

## Quick start

```python
from polyatomicdb import PolyatomicDB

with PolyatomicDB() as db:
    hits = db.search("dioxide")
    print(hits[0].name, hits[0].canonical_formula, hits[0].molar_mass)

    clo2 = db.get_by_formula("ClO2")
    print(clo2[0].name)
```

## CLI

```bash
polyatomicdb search "dioxide" --limit 10
polyatomicdb formula "C6H6"
polyatomicdb elements Cl O
```

## Notes

- Formula parsing supports simple element-count syntax (e.g., `Cl2F3P`, `C6H6O`).
- Parentheses, charges, hydrates, and dot notation are not yet supported.
- The SQLite DB is bundled inside the package under `polyatomicdb/data/`.
