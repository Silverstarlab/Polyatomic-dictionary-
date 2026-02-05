"""
Chemistry utilities:
- Formula parsing (supports simple element-count syntax like C6H6, Cl2F3P)
- Canonicalization (Hill system for organic; alphabetical for inorganic)
- Molar mass computation
"""

from __future__ import annotations

import re
from typing import Dict, Optional

ATOMIC_WEIGHTS = {
  "H": 1.00794,
  "He": 4.002602,
  "Li": 6.941,
  "Be": 9.012182,
  "B": 10.811,
  "C": 12.0107,
  "N": 14.0067,
  "O": 15.9994,
  "F": 18.9984032,
  "Ne": 20.1797,
  "Na": 22.98976928,
  "Mg": 24.305,
  "Al": 26.9815386,
  "Si": 28.0855,
  "P": 30.973762,
  "S": 32.065,
  "Cl": 35.453,
  "Ar": 39.948,
  "K": 39.0983,
  "Ca": 40.078,
  "Sc": 44.955912,
  "Ti": 47.867,
  "V": 50.9415,
  "Cr": 51.9961,
  "Mn": 54.938045,
  "Fe": 55.845,
  "Co": 58.933195,
  "Ni": 58.6934,
  "Cu": 63.546,
  "Zn": 65.38,
  "Ga": 69.723,
  "Ge": 72.64,
  "As": 74.9216,
  "Se": 78.96,
  "Br": 79.904,
  "Kr": 83.798,
  "Rb": 85.4678,
  "Sr": 87.62,
  "Y": 88.90585,
  "Zr": 91.224,
  "Nb": 92.90638,
  "Mo": 95.96,
  "Tc": 98.0,
  "Ru": 101.07,
  "Rh": 102.9055,
  "Pd": 106.42,
  "Ag": 107.8682,
  "Cd": 112.411,
  "In": 114.818,
  "Sn": 118.71,
  "Sb": 121.76,
  "Te": 127.6,
  "I": 126.90447,
  "Xe": 131.293,
  "Cs": 132.9054519,
  "Ba": 137.327,
  "La": 138.90547,
  "Ce": 140.116,
  "Pr": 140.90765,
  "Nd": 144.242,
  "Sm": 150.36,
  "Eu": 151.964,
  "Gd": 157.25,
  "Tb": 158.92535,
  "Dy": 162.5,
  "Ho": 164.93032,
  "Er": 167.259,
  "Tm": 168.93421,
  "Yb": 173.054,
  "Lu": 174.9668,
  "Hf": 178.49,
  "Ta": 180.94788,
  "W": 183.84,
  "Re": 186.207,
  "Os": 190.23,
  "Ir": 192.217,
  "Pt": 195.084,
  "Au": 196.966569,
  "Hg": 200.59,
  "Tl": 204.3833,
  "Pb": 207.2,
  "Bi": 208.9804,
  "Th": 232.03806,
  "U": 238.02891
}

_ELEMENT_RE = re.compile(r"([A-Z][a-z]?)(\d*)")

def _clean_formula(formula: str) -> str:
    f = formula.strip().replace(" ", "")
    # Common OCR artifacts
    f = f.replace("A1", "Al")   # Al -> A1
    f = f.replace("0", "O")     # O -> 0
    f = f.replace("Clz", "Cl2") # Cl2 -> Clz
    return f

def parse_formula(formula: str) -> Dict[str, int]:
    """Parse a chemical formula into element counts (simple syntax only)."""
    f = _clean_formula(formula)
    if not f:
        raise ValueError("Empty formula")
    counts: Dict[str, int] = {}
    pos = 0
    for m in _ELEMENT_RE.finditer(f):
        if m.start() != pos:
            raise ValueError(f"Unsupported formula syntax near: {f[pos:]}")
        elem, num = m.group(1), m.group(2)
        n = int(num) if num else 1
        counts[elem] = counts.get(elem, 0) + n
        pos = m.end()
    if pos != len(f):
        raise ValueError(f"Unsupported formula syntax near: {f[pos:]}")
    return counts

def is_organic_from_elements(elements: Dict[str, int]) -> bool:
    return "C" in elements

def canonicalize_formula(elements: Dict[str, int], organic: Optional[bool] = None) -> str:
    """Organic: Hill system; Inorganic: alphabetical."""
    if organic is None:
        organic = is_organic_from_elements(elements)
    if organic:
        order = []
        if "C" in elements: order.append("C")
        if "H" in elements: order.append("H")
        order += sorted([e for e in elements.keys() if e not in ("C", "H")])
    else:
        order = sorted(elements.keys())
    parts = []
    for e in order:
        n = elements[e]
        parts.append(e + (str(n) if n != 1 else ""))
    return "".join(parts)

def molar_mass(elements: Dict[str, int]) -> Optional[float]:
    """Compute molar mass in g/mol. Returns None if unknown element exists."""
    total = 0.0
    for e, n in elements.items():
        w = ATOMIC_WEIGHTS.get(e)
        if w is None:
            return None
        total += w * float(n)
    return total
