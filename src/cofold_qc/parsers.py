import json
from pathlib import Path
from typing import Any

from cofold_qc.schema import ConfidenceRecord


def detect_model(data: dict[str, Any]) -> str:
    """Detect co-folding model format by inspecting JSON keys."""
    if "ranking_score" in data or "fraction_disordered" in data:
        return "af3"
    if "confidence_score" in data or "chains_ptm" in data:
        return "boltz2"
    if "aggregate_score" in data or "has_inter_chain_clashes" in data:
        return "chai1"
    raise ValueError(
        "Unrecognized confidence JSON format. Expected AlphaFold 3, Boltz-2, or Chai-1 keys."
    )


def parse_confidence_json(file_path: str | Path) -> ConfidenceRecord:
    """Read a confidence JSON file and convert it into a unified ConfidenceRecord."""
    path = Path(file_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    model = detect_model(data)

    if model == "af3":
        has_clash = data.get("has_clash")
        return ConfidenceRecord(
            source_file=path.name,
            model="af3",
            ptm=data.get("ptm"),
            iptm=data.get("iptm"),
            overall_score=data.get("ranking_score"),
            fraction_disordered=data.get("fraction_disordered"),
            has_clash=bool(has_clash) if has_clash is not None else None,
            chain_ptm=[float(x) for x in data.get("chain_ptm", [])],
        )

    if model == "boltz2":
        chains_ptm_raw = data.get("chains_ptm") or {}
        chain_ptm = [float(chains_ptm_raw[k]) for k in sorted(chains_ptm_raw.keys())]
        return ConfidenceRecord(
            source_file=path.name,
            model="boltz2",
            ptm=data.get("ptm"),
            iptm=data.get("iptm"),
            overall_score=data.get("confidence_score"),
            complex_plddt=data.get("complex_plddt"),
            has_clash=None,  # Will be computed directly from 3D structure later
            chain_ptm=chain_ptm,
        )

    # chai1
    has_clash = data.get("has_inter_chain_clashes")
    return ConfidenceRecord(
        source_file=path.name,
        model="chai1",
        ptm=data.get("ptm"),
        iptm=data.get("iptm"),
        overall_score=data.get("aggregate_score"),
        has_clash=bool(has_clash) if has_clash is not None else None,
        chain_ptm=[float(x) for x in data.get("per_chain_ptm", [])],
    )
