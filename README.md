# cofold-qc

Lightweight, zero-dependency Python CLI and interactive 3D web workbench for auditing co-folding structure outputs (.pdb / .cif) and confidence JSON summaries from **AlphaFold 3**, **Boltz-2**, and **Chai-1**.

## Features

- **Multi-model unified schema (`schema.py`, `parsers.py`):** Auto-detects AlphaFold 3, Boltz-2, and Chai-1 confidence JSON outputs by inspecting schema keys and normalizes them into one canonical `ConfidenceRecord`.
- **Configurable QC gating (`rules.py`):** Assigns `PASS` / `WARN` / `FAIL` with human-readable reasons and adjustable thresholds (`--iptm-pass`, `--iptm-warn`, `--strict` exit codes for CI/pipelines).
- **3D structural QC (`structure.py`):** Pure-Python `.pdb` and `.cif` coordinate parser computing heavy-atom inter-chain contacts (<= 5.0 A), steric clashes (< 2.0 A), minimum inter-chain distance, and mean B-factor / pLDDT.
- **SQLite run history (`db.py`):** Stores evaluated QC runs in a local SQLite database with parameterized SQL filtering (`status`, `model`, `min_iptm`).
- **Interactive Bilingual Web Workbench (`web/index.html`):** EN/TR toggle, multi-file upload, live RCSB PDB fetching, 3Dmol.js Cartoon/Stick/Sphere viewer with tight-contact and clash overlays, distance and chain B-factor/pLDDT charts, chain-pair contact heatmap, clickable hotspot zoom, CSV export, and downloadable HTML report.
- **Reproducible engineering:** `pytest` suite, GitHub Actions CI (Python 3.11 and 3.12), and a minimal `Dockerfile` verified with Podman/Docker.

## Quick Start

### 1. Local CLI & Tests

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e . pytest
    pytest -v
    cofold-qc check data/samples/
    cofold-qc check data/samples/ --iptm-pass 0.70 --format json

### 2. Container (Docker or Podman)

    podman build -t cofold-qc:0.1.0 .
    podman run --rm -v "$PWD/data:/data:ro,Z" cofold-qc:0.1.0 check /data/samples/

### 3. Interactive 3D Web Workbench

Open `web/index.html` in any modern browser, click **Fetch PDB** (`1BRS`), or drag and drop local `.pdb`, `.cif`, and `.json` files.

## Validation & Limitations

- **Real crystal structure check (`data/samples/1BRS.pdb`):** Parses **5,153 heavy atoms** across **6 chains (A-F)**, reporting **2,859 inter-chain contacts (<= 5.0 A)**, **0 steric clashes (< 2.0 A)**, minimum inter-chain distance **2.31 A**, and mean crystallographic B-factor **27.66 A^2**.
- **B-factor vs. pLDDT:** Experimental X-ray PDBs store thermal displacement in the B-factor column (lower = more ordered), whereas AlphaFold/Boltz/Chai outputs store per-atom `pLDDT` (higher = more confident).
- **Heuristic thresholds:** Default `ipTM` (0.75 / 0.60), `pTM` (0.70 / 0.50), and clash (2.0 A) cutoffs are configurable screening heuristics, not absolute biological ground truth.

## License

MIT
