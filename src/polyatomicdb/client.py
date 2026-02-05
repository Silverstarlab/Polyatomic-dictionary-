from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

from .chem import parse_formula, canonicalize_formula, molar_mass

try:
    from importlib import resources as importlib_resources
except Exception:  # pragma: no cover
    import importlib_resources  # type: ignore


@dataclass(frozen=True)
class Molecule:
    id: str
    class_: str
    name: str
    formula_guess: str
    canonical_formula: str
    elements: Dict[str, int]
    molar_mass: Optional[float]
    parse_quality: str
    aliases: List[str]
    reference_raw: str
    source_page: Optional[int]
    source: str


class PolyatomicDB:
    """Offline-first client for the bundled SQLite database."""

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_path = str(importlib_resources.files("polyatomicdb.data").joinpath("polyatomic_molecules.sqlite"))
        self.db_path = db_path
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "PolyatomicDB":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def _has_fts(self) -> bool:
        cur = self._conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='molecules_fts'")
        return cur.fetchone() is not None

    def _row_to_molecule(self, row: sqlite3.Row) -> Molecule:
        elements = json.loads(row["elements_json"]) if row["elements_json"] else {}
        aliases = json.loads(row["aliases_json"]) if row["aliases_json"] else []
        mm = row["molar_mass"]
        if mm is None and elements:
            mm = molar_mass(elements)
        return Molecule(
            id=row["id"],
            class_=row["class"],
            name=row["name"],
            formula_guess=row["formula_guess"],
            canonical_formula=row["canonical_formula"],
            elements=elements,
            molar_mass=mm,
            parse_quality=row["parse_quality"],
            aliases=aliases,
            reference_raw=row["reference_raw"] or "",
            source_page=row["source_page"],
            source=row["source"] or "",
        )

    def search(self, q: str, limit: int = 25) -> List[Molecule]:
        q = (q or "").strip()
        if not q:
            return []
        if self._has_fts():
            sql = """
            SELECT m.*
            FROM molecules_fts f
            JOIN molecules m ON m.id = f.id
            WHERE molecules_fts MATCH ?
            LIMIT ?
            """
            rows = self._conn.execute(sql, (q, limit)).fetchall()
        else:
            like = f"%{q}%"
            rows = self._conn.execute(
                "SELECT * FROM molecules WHERE name LIKE ? OR formula_guess LIKE ? LIMIT ?",
                (like, like, limit),
            ).fetchall()
        return [self._row_to_molecule(r) for r in rows]

    def get_by_formula(self, formula: str) -> List[Molecule]:
        formula = (formula or "").strip()
        if not formula:
            return []
        canonical = None
        try:
            elems = parse_formula(formula)
            canonical = canonicalize_formula(elems)
        except Exception:
            canonical = None

        if canonical:
            rows = self._conn.execute(
                "SELECT * FROM molecules WHERE canonical_formula = ?",
                (canonical,),
            ).fetchall()
            if rows:
                return [self._row_to_molecule(r) for r in rows]

        rows = self._conn.execute(
            "SELECT * FROM molecules WHERE formula_guess = ?",
            (formula,),
        ).fetchall()
        return [self._row_to_molecule(r) for r in rows]

    def filter_by_elements(self, elements: Sequence[str], limit: int = 100) -> List[Molecule]:
        els = [e.strip() for e in elements if e and e.strip()]
        if not els:
            return []
        where = " AND ".join(["elements_json LIKE ?"] * len(els))
        params = [f'%"{e}":%' for e in els] + [limit]
        sql = f"SELECT * FROM molecules WHERE {where} LIMIT ?"
        rows = self._conn.execute(sql, params).fetchall()
        return [self._row_to_molecule(r) for r in rows]
