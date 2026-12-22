import json
from pathlib import Path

import pytest

from cofold_qc.parsers import parse_confidence_json
from cofold_qc.rules import QCThresholds, evaluate_record
from cofold_qc.structure import analyze_structure

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def test_af3_passes_default_qc():
    rec = evaluate_record(parse_confidence_json(SAMPLES / "af3_summary.json"))
    assert rec.model == "af3"
    assert rec.has_clash is False
    assert rec.status == "PASS"


def test_boltz2_warns_when_gray_zone_and_missing_clash():
    rec = evaluate_record(parse_confidence_json(SAMPLES / "boltz2_confidence.json"))
    assert rec.model == "boltz2"
    assert rec.has_clash is None
    assert rec.status == "WARN"


def test_chai1_fails_on_clash_and_low_iptm():
    rec = evaluate_record(parse_confidence_json(SAMPLES / "chai1_scores.json"))
    assert rec.model == "chai1"
    assert rec.has_clash is True
    assert rec.status == "FAIL"


def test_unknown_json_raises_value_error(tmp_path: Path):
    bad = tmp_path / "weird.json"
    bad.write_text(json.dumps({"foo": 123}), encoding="utf-8")
    with pytest.raises(ValueError):
        parse_confidence_json(bad)


def test_structure_clash_detection():
    clean = analyze_structure(SAMPLES / "clean_complex.pdb")
    clash = analyze_structure(SAMPLES / "clashing_complex.pdb")
    assert clean.interchain_clashes == 0
    assert clash.interchain_clashes == 1
    assert clash.min_interchain_dist < 2.0


def test_relaxed_threshold_changes_boltz2_reason():
    rec = evaluate_record(
        parse_confidence_json(SAMPLES / "boltz2_confidence.json"),
        thresholds=QCThresholds(iptm_pass=0.70),
    )
    assert all("gray zone" not in r for r in rec.reasons)
