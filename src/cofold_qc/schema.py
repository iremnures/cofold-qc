from dataclasses import asdict, dataclass, field
from typing import Any, Optional


@dataclass
class ConfidenceRecord:
    """Unified confidence and QC summary across co-folding models."""

    source_file: str
    model: str  # "af3", "boltz2", or "chai1"
    ptm: Optional[float] = None
    iptm: Optional[float] = None
    overall_score: Optional[float] = None
    complex_plddt: Optional[float] = None
    fraction_disordered: Optional[float] = None
    has_clash: Optional[bool] = None
    chain_ptm: list[float] = field(default_factory=list)
    status: str = "PENDING"
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
