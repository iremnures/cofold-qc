<img src="docs/assets/cover.png" alt="Protein Complex QC — cofold-qc" width="100%" />

A command-line tool and interactive 3D viewer for quality control of co-folded protein complexes from **AlphaFold 3**, **Boltz-2**, and **Chai-1**.

<p>
  <a href="https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml"><img src="https://github.com/iremnures/cofold-qc/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-0f4c81" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/container-Docker%20%7C%20Podman-2496ED" alt="Docker or Podman" />
  <img src="https://img.shields.io/badge/license-MIT-1a7f37" alt="MIT License" />
</p>

**[Open 1BRS Demo](https://iremnures.github.io/cofold-qc/web/?demo=1brs)** · [3D Workbench](https://iremnures.github.io/cofold-qc/web/)

[![1BRS structure and geometric QC in the cofold-qc workbench](docs/assets/1brs-viewer.png)](https://iremnures.github.io/cofold-qc/web/?demo=1brs)

> *Note: The cover chains are illustrative design artwork. Live 3D structure inspection runs in the interactive viewer above using real `.pdb` / `.cif` coordinates.*

---

## Confidence QC — Example JSON Inputs

Running the confidence CLI on the included multi-model sample summaries:

    $ cofold-qc check data/samples/
    FILE                     | MODEL  |   PTM |  IPTM | STATUS | REASONS
    --------------------------------------------------------------------
    af3_summary.json         | af3    |  0.84 |  0.78 | PASS   | all configured thresholds satisfied
    boltz2_confidence.json   | boltz2 |  0.81 |  0.74 | WARN   | clash status missing from JSON; iptm 0.74 in gray zone (0.60-0.75)
    chai1_scores.json        | chai1  |  0.71 |  0.54 | FAIL   | steric clash detected; iptm 0.54 < 0.60
    --------------------------------------------------------------------
    Summary: total=3  PASS=1  WARN=1  FAIL=1

## Structure QC — Experimental Barnase–Barstar (1BRS)

After installation, run the Python geometry check from the repository root:

    python -c "from cofold_qc.structure import analyze_structure; print(analyze_structure('data/samples/1BRS.pdb'))"

Geometry summary:

    File=1BRS.pdb | atoms=5153 | chains=['A', 'B', 'C', 'D', 'E', 'F']
    contacts=2859 | clashes=0 | min_d=2.31 A | mean_B=27.66

The geometry check reported a minimum inter-chain heavy-atom distance of 2.31 Å and flagged 0 pairs below the 2.0 Å clash cutoff. Chain C had the highest mean crystallographic B-factor (42.1 Å², compared with 21.7–28.4 Å² for the other chains).

<img src="docs/assets/1brs-diagnostics.png" alt="1BRS distance distribution, per-chain B-factor, chain-pair contact heatmap, and interface hotspots" width="100%" />

### Exported HTML Report

<img src="docs/assets/1brs-report.png" alt="Exported cofold-qc structural QC HTML report" width="100%" />

---

## Quickstart

### Local CLI & Tests

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e . pytest
    pytest -v
    cofold-qc check data/samples/

### Container (Docker or Podman)

    podman build -t cofold-qc:0.1.0 .
    podman run --rm -v "$PWD/data:/data:ro,Z" cofold-qc:0.1.0 check /data/samples/

Replace `podman` with `docker` if you use Docker.

### Nextflow Batch Pipeline (Optional)

Run parallel QC across a folder of confidence JSONs and merge results into `results/qc_summary.csv`:

    nextflow run pipelines/main.nf -c pipelines/nextflow.config
    # Resume from cache or run inside the container:
    nextflow run pipelines/main.nf -c pipelines/nextflow.config -resume
    nextflow run pipelines/main.nf -c pipelines/nextflow.config -profile podman

### Interactive 3D Viewer

Open [https://iremnures.github.io/cofold-qc/web/](https://iremnures.github.io/cofold-qc/web/) (or open `web/index.html` locally) to upload `.pdb` / `.cif` / `.json` files or fetch structures live from RCSB PDB (`1BRS`, `4HHB`). Supports Cartoon/Stick/Sphere views, tight-contact (`2.0–3.5 Å`) and clash (`< 2.0 Å`) overlays, chain-pair contact heatmap, clickable hotspot zoom, EN/TR toggle, CSV export, and downloadable HTML reports.

---

## QC Checks Reference

| Check | What it measures | How to read it | Default threshold |
| :--- | :--- | :--- | :--- |
| **`ipTM`** | Interface confidence between chains | Higher = more reliable binding geometry | `PASS >= 0.75` · `WARN 0.60–0.75` · `FAIL < 0.60` |
| **`pTM`** | Global complex fold confidence | Higher = more reliable overall shape | `PASS >= 0.70` · `WARN 0.50–0.70` · `FAIL < 0.50` |
| **`has_clash` (JSON)** | Model-reported steric clash flag | `True` flags overlap; `missing` triggers geometry check | `True -> FAIL` · `None -> WARN` |
| **Inter-chain contacts (3D)** | Heavy-atom pairs across chains | `0` indicates non-interacting chains | `<= 5.0 Å` (`2.0–3.5 Å` tight) |
| **Steric clashes (3D)** | Physically overlapping heavy atoms | `> 0` indicates impossible atomic overlap | `< 2.0 Å -> FAIL` |
| **B-factor / `pLDDT`** | Crystal mobility or predicted confidence | X-ray B: *lower = ordered* · AF `pLDDT`: *higher = confident* | Informational (per-chain mean) |

Default thresholds are configurable screening heuristics (`--iptm-pass`, `--iptm-warn`), not absolute biological ground truth.

## License

MIT
