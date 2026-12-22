import argparse
import json
import sys
from pathlib import Path

from cofold_qc.parsers import parse_confidence_json
from cofold_qc.rules import QCThresholds, evaluate_record
from cofold_qc.schema import ConfidenceRecord


def collect_json_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    if target.is_dir():
        return sorted(target.glob("*.json"))
    raise FileNotFoundError(f"Path not found: {target}")


def format_table(records: list[ConfidenceRecord]) -> str:
    header = f"{'FILE':24s} | {'MODEL':6s} | {'PTM':>5s} | {'IPTM':>5s} | {'STATUS':6s} | REASONS"
    sep = "-" * len(header)
    lines = [header, sep]
    for r in records:
        ptm = f"{r.ptm:.2f}" if r.ptm is not None else "  -  "
        iptm = f"{r.iptm:.2f}" if r.iptm is not None else "  -  "
        reasons = "; ".join(r.reasons)
        lines.append(
            f"{r.source_file:24s} | {r.model:6s} | {ptm:>5s} | {iptm:>5s} | {r.status:6s} | {reasons}"
        )
    counts = {s: sum(1 for r in records if r.status == s) for s in ("PASS", "WARN", "FAIL")}
    lines.append(sep)
    lines.append(f"Summary: total={len(records)}  PASS={counts['PASS']}  WARN={counts['WARN']}  FAIL={counts['FAIL']}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="cofold-qc",
        description="Check co-folding structure (.cif/.pdb) and confidence JSON outputs.",
    )
    parser.add_argument("--version", action="version", version="cofold-qc 0.1.0")

    subparsers = parser.add_subparsers(dest="command", required=True)
    check_p = subparsers.add_parser("check", help="Evaluate one JSON file or a directory of JSON files.")
    check_p.add_argument("target", type=Path, help="Path to a confidence JSON file or folder.")
    check_p.add_argument("--iptm-pass", type=float, default=0.75, help="ipTM threshold for PASS (default: 0.75).")
    check_p.add_argument("--iptm-warn", type=float, default=0.60, help="ipTM threshold for WARN (default: 0.60).")
    check_p.add_argument("--format", choices=("table", "json"), default="table", help="Output format.")
    check_p.add_argument("--strict", action="store_true", help="Exit with code 1 if any record is FAIL.")

    args = parser.parse_args()

    if args.command == "check":
        files = collect_json_files(args.target)
        if not files:
            print(f"No .json files found in {args.target}", file=sys.stderr)
            sys.exit(1)

        thresholds = QCThresholds(iptm_pass=args.iptm_pass, iptm_warn=args.iptm_warn)
        records = [evaluate_record(parse_confidence_json(f), thresholds) for f in files]

        if args.format == "json":
            print(json.dumps([r.to_dict() for r in records], indent=2))
        else:
            print(format_table(records))

        if args.strict and any(r.status == "FAIL" for r in records):
            sys.exit(1)


if __name__ == "__main__":
    main()
