from dataclasses import dataclass

from cofold_qc.schema import ConfidenceRecord


@dataclass(frozen=True)
class QCThresholds:
    """Configurable scientific thresholds for co-folding QC gating."""

    iptm_pass: float = 0.75
    iptm_warn: float = 0.60
    ptm_pass: float = 0.70
    ptm_warn: float = 0.50
    max_disordered_fraction: float = 0.50


def evaluate_record(
    record: ConfidenceRecord,
    thresholds: QCThresholds | None = None,
) -> ConfidenceRecord:
    """Assign PASS / WARN / FAIL status and human-readable reasons."""
    cfg = thresholds or QCThresholds()
    failed: list[str] = []
    warnings: list[str] = []

    if record.has_clash is True:
        failed.append("steric clash detected")
    elif record.has_clash is None:
        warnings.append("clash status missing from JSON")

    if record.iptm is not None:
        if record.iptm < cfg.iptm_warn:
            failed.append(f"iptm {record.iptm:.2f} < {cfg.iptm_warn:.2f}")
        elif record.iptm < cfg.iptm_pass:
            warnings.append(f"iptm {record.iptm:.2f} in gray zone ({cfg.iptm_warn:.2f}-{cfg.iptm_pass:.2f})")

    if record.ptm is not None:
        if record.ptm < cfg.ptm_warn:
            failed.append(f"ptm {record.ptm:.2f} < {cfg.ptm_warn:.2f}")
        elif record.ptm < cfg.ptm_pass:
            warnings.append(f"ptm {record.ptm:.2f} below {cfg.ptm_pass:.2f}")

    if (
        record.fraction_disordered is not None
        and record.fraction_disordered > cfg.max_disordered_fraction
    ):
        warnings.append(
            f"high disorder fraction {record.fraction_disordered:.2f} > {cfg.max_disordered_fraction:.2f}"
        )

    if failed:
        record.status = "FAIL"
        record.reasons = failed + warnings
    elif warnings:
        record.status = "WARN"
        record.reasons = warnings
    else:
        record.status = "PASS"
        record.reasons = ["all configured thresholds satisfied"]

    return record
