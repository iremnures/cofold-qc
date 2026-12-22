# cofold-qc

[[https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml/badge.svg]](https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml)
[https://img.shields.io/badge/python-3.10%2B-0f4c81]
[https://img.shields.io/badge/container-Docker%20%7C%20Podman-2496ED]
[https://img.shields.io/badge/license-MIT-1a7f37]

Lightweight, zero-dependency Python CLI and interactive 3D web workbench for quality control of co-folding protein complex outputs (`.pdb` / `.cif` and confidence `.json`) from **AlphaFold 3**, **Boltz-2**, and **Chai-1**.

**Live Demo:** [https://iremnures.github.io/cofold-qc/web/](https://iremnures.github.io/cofold-qc/web/)

[docs/assets/1brs_qc.svg]

## Overview

Comparing predicted protein complexes across AlphaFold 3, Boltz-2, and Chai-1 introduces three recurring issues: mismatched confidence JSON keys, missing steric-clash flags in some JSON outputs, and slow manual inspection. `cofold-qc` provides a fast, CPU-only tool to normalize confidence summaries, verify 3D inter-chain geometry directly from atomic coordinates, store runs in SQLite, and inspect structures interactively in the browser.

## Unified Confidence Schema

`src/cofold_qc/parsers.py` detects the source model by inspecting JSON keys (not filenames) and normalizes outputs into one canonical `ConfidenceRecord`:

| Unified Field | AlphaFold 3 | Boltz-2 | Chai-1 |
| :--- | :--- | :--- | :--- |
| `overall_score` | `ranking_score` | `confidence_score` | `aggregate_score` |
| `iptm` | `iptm` | `iptm` | `iptm` |
| `ptm` | `ptm` | `ptm` | `ptm` |
| `has_clash` | `has_clash` | *computed from 3D* | `has_inter_chain_clashes` |
| `chain_ptm` | `chain_ptm` | `chains_ptm` | `per_chain_ptm` |

## Installation & Usage

### Local CLI & Tests

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e . pytest

    pytest -v
    cofold-qc check data/samples/
    cofold-qc check data/samples/ --iptm-pass 0.70 --format json

### Container (Docker or Podman)

    podman build -t cofold-qc:0.1.0 .
    podman run --rm -v "$PWD/data:/data:ro,Z" cofold-qc:0.1.0 check /data/samples/

Replace `podman` with `docker` if using Docker.

### Web Workbench

Open [https://iremnures.github.io/cofold-qc/web/](https://iremnures.github.io/cofold-qc/web/) or open `web/index.html` locally to drag and drop `.pdb`, `.cif`, and `.json` files or fetch structures live from RCSB PDB (`1BRS`, `4HHB`). Features include:

- **3Dmol.js viewer** (Cartoon / Stick / Sphere, colored by Chain or B-factor/pLDDT)
- **Contact overlays** for tight interface links (`2.0-3.5 A`) and steric clashes (`< 2.0 A`)
- **Charts & diagnostics**: distance distribution, per-chain mean B-factor/pLDDT, chain-pair contact heatmap, and clickable hotspot table
- **Export**: bilingual UI (`EN` / `TR`), CSV export, and downloadable HTML report

## Validation & Limitations

| Sample | Source Type | Heavy Atoms | Chains | Contacts (<= 5 A) | Clashes (< 2 A) | Min Dist (A) | Mean B / pLDDT |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `1BRS.pdb` | Experimental X-ray | 5,153 | A-F | 2,859 | 0 | 2.31 | 27.66 |
| `clean_complex.pdb` | Positive control | 4 | A-B | 2 | 0 | 4.20 | 87.45 |
| `clashing_complex.pdb` | Negative control | 4 | A-B | 3 | 1 | 1.03 | 64.12 |

- **B-factor vs. pLDDT:** Experimental X-ray PDBs store thermal displacement in the B-factor column (*lower = more ordered*), whereas AlphaFold/Boltz/Chai predictions store per-atom `pLDDT` (*higher = more confident*).
- **Heuristic thresholds:** Default `ipTM` (`0.75` / `0.60`), `pTM` (`0.70` / `0.50`), and clash (`2.0 A`) cutoffs are configurable screening heuristics, not absolute biological ground truth.

## Project Structure

    .github/workflows/ci.yml   # GitHub Actions CI (Python 3.11 & 3.12)
    data/samples/              # Sample JSONs, controls, and 1BRS.pdb
    docs/assets/1brs_qc.svg    # Generated benchmark figure
    src/cofold_qc/             # schema, parsers, rules, structure, db, report, cli
    tests/test_qc.py           # Automated pytest suite
    web/index.html             # Interactive 3D QC workbench (EN/TR)
    Dockerfile                 # Python 3.12-slim container
    pyproject.toml             # Package metadata & CLI entrypoint

## License

MIT
