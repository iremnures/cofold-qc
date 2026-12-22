<div align="center">

# cofold-qc

**Lightweight quality control CLI & interactive 3D workbench for AlphaFold 3, Boltz-2, and Chai-1**

<p align="center">
  <a href="https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml"><img src="https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-0f4c81" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/container-Docker%20%7C%20Podman-2496ED" alt="Docker or Podman" />
  <img src="https://img.shields.io/badge/license-MIT-1a7f37" alt="MIT License" />
</p>

**[Launch Live 3D Workbench](https://iremnures.github.io/cofold-qc/web/)** &nbsp;·&nbsp; **[Quick Start](#quick-start)** &nbsp;·&nbsp; **[Validation](#validation--limitations)**

</div>

<p align="center">
  <img src="docs/assets/workbench_en.jpg" alt="cofold-qc interactive 3D protein QC workbench showing 1BRS barnase-barstar complex, contact distance histogram, and per-chain B-factor chart" width="920" />
</p>

## Why cofold-qc?

Comparing protein complexes across **AlphaFold 3**, **Boltz-2**, and **Chai-1** creates three everyday bottlenecks: different confidence JSON schemas, missing steric-clash flags in some JSON summaries, and slow manual inspection. `cofold-qc` unifies all three into a single, CPU-only tool (no GPU required).

## Unified Confidence Schema

`parsers.py` auto-detects the source model from JSON keys (never filenames) and maps each output into one canonical `ConfidenceRecord`:

| Unified Field | AlphaFold 3 | Boltz-2 | Chai-1 |
| :--- | :--- | :--- | :--- |
| `overall_score` | `ranking_score` | `confidence_score` | `aggregate_score` |
| `iptm` | `iptm` | `iptm` | `iptm` |
| `ptm` | `ptm` | `ptm` | `ptm` |
| `has_clash` | `has_clash` | *computed from 3D* | `has_inter_chain_clashes` |
| `chain_ptm` | `chain_ptm` | `chains_ptm` | `per_chain_ptm` |

## Key Capabilities

- **Configurable QC gating (`rules.py`):** Assigns `PASS` / `WARN` / `FAIL` verdicts with human-readable reasons, adjustable thresholds (`--iptm-pass`, `--iptm-warn`), and `--strict` exit codes for automated pipelines.
- **Pure-Python 3D geometry QC (`structure.py`):** Zero-dependency `.pdb` / `.cif` coordinate parser measuring inter-chain heavy-atom contacts (<= 5.0 A), steric clashes (< 2.0 A), minimum distance, and mean B-factor / pLDDT.
- **SQLite run history (`db.py`):** Parameterized SQL storage and filtering (`status`, `model`, `min_iptm`) across batch runs.
- **Interactive 3D Web Workbench (`web/index.html`):** Upload multiple `.pdb` / `.cif` / `.json` files or fetch live from RCSB PDB (`1BRS`, `4HHB`). Features 3Dmol.js Cartoon/Stick/Sphere views, tight-contact (green) and clash (red) overlays, distance histogram, per-chain B-factor/pLDDT chart, chain-pair contact heatmap, clickable hotspot zoom, EN/TR UI toggle, CSV export, and downloadable HTML report.
- **Reproducible engineering:** `pytest` suite, **GitHub Actions CI** (Python 3.11 & 3.12), and a minimal `Dockerfile` verified with Podman/Docker.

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

*(Replace `podman` with `docker` if you use Docker.)*

## Validation & Limitations

| Sample | Type | Heavy Atoms | Chains | Contacts (<= 5 A) | Clashes (< 2 A) | Min Dist (A) | Mean B / pLDDT |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `1BRS.pdb` | Experimental X-ray complex | 5,153 | A-F | 2,859 | 0 | 2.31 | 27.66 |
| `clean_complex.pdb` | Positive control | 4 | A-B | 2 | 0 | 4.20 | 87.45 |
| `clashing_complex.pdb` | Negative control (clash) | 4 | A-B | 3 | 1 | 1.03 | 64.12 |

- **B-factor vs. pLDDT:** Experimental X-ray PDBs store thermal mobility in the B-factor column (*lower = more ordered*), whereas AlphaFold/Boltz/Chai outputs store per-atom `pLDDT` (*higher = more confident*). Always interpret this value according to source file type.
- **Screening heuristics:** Default `ipTM` (0.75 / 0.60), `pTM` (0.70 / 0.50), and clash (2.0 A) cutoffs are configurable practical screening heuristics, not absolute biological ground truth.

## License

MIT
