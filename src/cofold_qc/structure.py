import math
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Atom:
    chain: str
    element: str
    x: float
    y: float
    z: float
    bfactor: float


@dataclass(frozen=True)
class StructureQC:
    """Lightweight 3D geometric QC summary computed directly from coordinates."""

    source_file: str
    atom_count: int
    chains: list[str]
    interchain_contacts: int
    interchain_clashes: int
    min_interchain_dist: Optional[float]
    mean_bfactor: Optional[float]


def _parse_pdb(path: Path) -> list[Atom]:
    atoms: list[Atom] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith(("ATOM  ", "HETATM")):
            continue
        chain = line[21].strip() or "?"
        x = float(line[30:38])
        y = float(line[38:46])
        z = float(line[46:54])
        bfactor = float(line[60:66]) if len(line) >= 66 and line[60:66].strip() else 0.0
        element = line[76:78].strip() if len(line) >= 78 else line[12:16].strip()[:1]
        atoms.append(Atom(chain=chain, element=element.upper(), x=x, y=y, z=z, bfactor=bfactor))
    return atoms


def _parse_cif(path: Path) -> list[Atom]:
    """Minimal mmCIF _atom_site parser (zero external dependencies)."""
    atoms: list[Atom] = []
    headers: list[str] = []
    in_atom_site = False

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            if in_atom_site and headers and atoms:
                break
            continue
        if line == "loop_":
            headers = []
            in_atom_site = False
            continue
        if line.startswith("_atom_site."):
            in_atom_site = True
            headers.append(line.split(".", 1)[1])
            continue
        if in_atom_site and headers:
            if line.startswith(("ATOM", "HETATM")):
                parts = line.split()
                row = dict(zip(headers, parts))
                chain = row.get("auth_asym_id") or row.get("label_asym_id") or "?"
                element = (row.get("type_symbol") or "C").upper()
                x = float(row["Cartn_x"])
                y = float(row["Cartn_y"])
                z = float(row["Cartn_z"])
                bfactor = float(row.get("B_iso_or_equiv", 0.0))
                atoms.append(Atom(chain=chain, element=element, x=x, y=y, z=z, bfactor=bfactor))
            else:
                break
    return atoms


def analyze_structure(
    file_path: str | Path,
    clash_cutoff: float = 2.0,
    contact_cutoff: float = 5.0,
) -> StructureQC:
    """Compute inter-chain contacts, steric clashes, and mean B-factor/pLDDT."""
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".pdb":
        atoms = _parse_pdb(path)
    elif suffix in (".cif", ".mmcif"):
        atoms = _parse_cif(path)
    else:
        raise ValueError(f"Unsupported structure format: {path.suffix} (expected .pdb or .cif)")

    # Ignore hydrogens for heavy-atom steric clash & contact checks
    heavy = [a for a in atoms if a.element != "H"]
    chains = sorted({a.chain for a in heavy})

    contacts = 0
    clashes = 0
    min_dist: Optional[float] = None

    for i in range(len(heavy)):
        a = heavy[i]
        for j in range(i + 1, len(heavy)):
            b = heavy[j]
            if a.chain == b.chain:
                continue
            d = math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))
            if min_dist is None or d < min_dist:
                min_dist = d
            if d <= contact_cutoff:
                contacts += 1
            if d < clash_cutoff:
                clashes += 1

    mean_b = round(sum(a.bfactor for a in heavy) / len(heavy), 2) if heavy else None
    return StructureQC(
        source_file=path.name,
        atom_count=len(heavy),
        chains=chains,
        interchain_contacts=contacts,
        interchain_clashes=clashes,
        min_interchain_dist=round(min_dist, 2) if min_dist is not None else None,
        mean_bfactor=mean_b,
    )
