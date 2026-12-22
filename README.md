# cofold-qc

[[https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml/badge.svg](https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml/badge.svg)]
[[https://img.shields.io/badge/python-3.10%2B-0f4c81](https://img.shields.io/badge/python-3.10%2B-0f4c81)]
[https://img.shields.io/badge/container-Docker%20%7C%20Podman-2496ED]
[https://img.shields.io/badge/license-MIT-1a7f37]

**[Try the Live 3D Web Workbench](https://iremnures.github.io/cofold-qc/web/)** - Lightweight, zero-dependency Python CLI and interactive bilingual (EN / TR) 3D web tool for quality control of co-folding protein complexes from **AlphaFold 3**, **Boltz-2**, and **Chai-1**.

## Why cofold-qc?

Computational biology teams rarely trust a single structure predictor. They compare **AlphaFold 3**, **Boltz-2**, and **Chai-1** side by side and run into three practical bottlenecks:

1. **Inconsistent confidence schemas:** AF3 uses `ranking_score`, Boltz-2 uses `confidence_score`, and Chai-1 uses `aggregate_score`.
2. **Blind spots in JSON scores:** Not every JSON summary reports steric clashes, so geometry must be verified directly from `.pdb` / `.cif` coordinates.
3. **Slow inspection loops:** Researchers need both a scriptable CLI (for CI/pipelines and batch screening) and an instant 3D visual check (to inspect risky clashes and reliable interface contacts).

`cofold-qc` solves all three on a standard CPU laptop — no GPU required.

## How It Works

    AF3 / Boltz-2 / Chai-1 (.json) --> Auto-detect & Unified Schema --> Configurable PASS / WARN / FAIL
    .pdb / .cif 3D Structures -------> Heavy-Atom Distance QC (A) ----> CLI Table / JSON / SQLite / 3D Web UI

## Features

- **Unified multi-model schema (`schema.py`, `parsers.py`):** Auto-detects AlphaFold 3, Boltz-2, and Chai-1 confidence JSON files by inspecting keys (not filenames) and normalizes them into one `ConfidenceRecord`.
- **Configurable QC gating (`rules.py`):** Produces `PASS` / `WARN` / `FAIL` verdicts with human-readable reasons, adjustable thresholds (`--iptm-pass`, `--iptm-warn`), and `--strict` exit codes for pipelines.
- **Pure-Python 3D structural QC (`structure.py`):** Parses `.pdb` and `.cif` coordinates with zero external dependencies, computing inter-chain contacts (<= 5.0 A), steric clashes (< 2.0 A), minimum inter-chain distance, and mean B-factor / pLDDT.
- **SQLite run history (`db.py`):** Persists QC results in a local SQLite database with parameterized SQL filtering (`status`, `model`, `min_iptm`).
- **Interactive 3D Web Workbench (`web/index.html`):** Upload multiple `.pdb`, `.cif`, and `.json` files or fetch live from RCSB PDB (`1BRS`, `4HHB`). Includes 3Dmol.js Cartoon/Stick/Sphere viewer, tight-contact (green) and clash (red) overlays, distance histogram, per-chain B-factor/pLDDT chart, chain-pair contact heatmap, clickable hotspot zoom, EN/TR toggle, CSV export, and downloadable HTML report.
- **Reproducible engineering:** `pytest` unit suite, **GitHub Actions CI** (Python 3.11 and 3.12), and a minimal `Dockerfile` verified with Podman/Docker.

## Quick Start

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

### Live Web Workbench

Open [https://iremnures.github.io/cofold-qc/web/](https://iremnures.github.io/cofold-qc/web/) (or open `web/index.html` locally), click **Fetch PDB** (`1BRS`), or drop your own `.pdb` / `.cif` / `.json` files.

## Validation & Limitations

- **Experimental crystal validation (`data/samples/1BRS.pdb`):** Accurately parses **5,153 heavy atoms** across **6 chains (A-F)**, reporting **2,859 inter-chain contacts (<= 5.0 A)**, **0 steric clashes (< 2.0 A)**, minimum inter-chain distance **2.31 A**, and mean crystallographic B-factor **27.66 A^2**.
- **B-factor vs. pLDDT:** Experimental X-ray crystal PDBs store thermal mobility in the B-factor column (lower = more ordered), whereas AlphaFold/Boltz/Chai outputs store per-atom `pLDDT` (higher = more confident). Always interpret this metric based on file origin.
- **Screening heuristics:** Default `ipTM` (0.75 / 0.60), `pTM` (0.70 / 0.50), and clash (2.0 A) cutoffs are practical, configurable screening heuristics — not absolute biological ground truth.

## Turkce Ozet

**cofold-qc**, AlphaFold 3, Boltz-2 ve Chai-1 gibi es-katlama modellerinin `.pdb` / `.cif` yapi dosyalarini ve guven `.json` ciktilarini GPU gerektirmeden denetleyen hafif bir Python CLI araci ve etkilesimli 3B web calisma masasidir (EN / TR). Uc farkli modelin skor semalarini tek ortak formatta birlestirir, dogrudan 3B koordinatlardan sterik cakisma ve arayuz temaslarini olcer, sonuclari SQLite'a kaydeder; pytest, GitHub Actions CI ve Docker/Podman ile tekrarlanabilir sekilde calisir.

## License

MIT
