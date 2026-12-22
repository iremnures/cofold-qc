import json
from pathlib import Path
from typing import Sequence

from cofold_qc.schema import ConfidenceRecord
from cofold_qc.structure import StructureQC


def generate_html_report(
    records: Sequence[ConfidenceRecord],
    structures: Sequence[tuple[StructureQC, str]],  # (qc, raw_pdb_text)
    output_path: str | Path,
) -> Path:
    """Generate a clean, self-contained HTML QC report with an embedded 3D viewer."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    counts = {s: sum(1 for r in records if r.status == s) for s in ("PASS", "WARN", "FAIL")}
    total_clashes = sum(s.interchain_clashes for s, _ in structures)

    records_json = json.dumps([r.to_dict() for r in records])
    structures_json = json.dumps(
        [
            {
                "name": s.source_file,
                "chains": s.chains,
                "atoms": s.atom_count,
                "contacts": s.interchain_contacts,
                "clashes": s.interchain_clashes,
                "min_dist": s.min_interchain_dist,
                "mean_plddt": s.mean_bfactor,
                "pdb": pdb_text,
            }
            for s, pdb_text in structures
        ]
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>cofold-qc — Structural QC Report</title>
<script src="https://3Dmol.org/build/3Dmol-min.js"></script>
<style>
  :root {{
    --bg: #f6f7f9;
    --surface: #ffffff;
    --ink: #14181f;
    --muted: #5a6472;
    --border: #e1e5eb;
    --pass-bg: #e7f6ec;
    --pass-ink: #116329;
    --warn-bg: #fff4e0;
    --warn-ink: #9a5700;
    --fail-bg: #fdecec;
    --fail-ink: #a40e26;
    --accent: #0f4c81;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
    line-height: 1.45;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; padding: 32px 24px 56px; }}
  header {{
    display: flex; justify-content: space-between; align-items: baseline;
    border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 24px;
  }}
  header h1 {{ margin: 0; font-size: 20px; font-weight: 600; letter-spacing: -0.02em; }}
  header .meta {{ font-size: 13px; color: var(--muted); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
  .kpis {{
    display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 12px; margin-bottom: 24px;
  }}
  .kpi {{
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 8px; padding: 14px 16px;
  }}
  .kpi .label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }}
  .kpi .val {{ font-size: 24px; font-weight: 600; margin-top: 4px; font-variant-numeric: tabular-nums; }}
  .kpi.pass .val {{ color: var(--pass-ink); }}
  .kpi.warn .val {{ color: var(--warn-ink); }}
  .kpi.fail .val {{ color: var(--fail-ink); }}
  .panel {{
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 8px; margin-bottom: 24px; overflow: hidden;
  }}
  .panel-head {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 12px 16px; border-bottom: 1px solid var(--border); background: #fafbfc;
  }}
  .panel-head h2 {{ margin: 0; font-size: 14px; font-weight: 600; }}
  .filters {{ display: flex; gap: 6px; }}
  button.btn {{
    background: #fff; border: 1px solid var(--border); color: var(--ink);
    padding: 4px 10px; border-radius: 6px; font-size: 12px; cursor: pointer;
  }}
  button.btn.active {{ background: var(--ink); color: #fff; border-color: var(--ink); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid var(--border); }}
  th {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); font-weight: 600; }}
  tr:last-child td {{ border-bottom: none; }}
  td.num {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
  .badge {{
    display: inline-block; padding: 2px 8px; border-radius: 999px;
    font-size: 11px; font-weight: 600; letter-spacing: 0.03em;
  }}
  .badge.PASS {{ background: var(--pass-bg); color: var(--pass-ink); }}
  .badge.WARN {{ background: var(--warn-bg); color: var(--warn-ink); }}
  .badge.FAIL {{ background: var(--fail-bg); color: var(--fail-ink); }}
  .viewer-grid {{ display: grid; grid-template-columns: 1fr 290px; }}
  #viewer {{ width: 100%; height: 380px; position: relative; background: #ffffff; }}
  .viewer-side {{ border-left: 1px solid var(--border); padding: 16px; font-size: 13px; }}
  .struct-item {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 8px 10px; border: 1px solid var(--border); border-radius: 6px;
    margin-bottom: 8px; cursor: pointer; background: #fff;
  }}
  .struct-item.active {{ border-color: var(--accent); background: #f0f5fa; }}
  .stat-row {{ display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid var(--border); }}
  .stat-row:last-child {{ border-bottom: none; }}
  .stat-row span:first-child {{ color: var(--muted); }}
  .stat-row span:last-child {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
  .note {{ font-size: 12px; color: var(--muted); margin-top: 12px; }}
  @media (max-width: 820px) {{
    .kpis {{ grid-template-columns: repeat(2, 1fr); }}
    .viewer-grid {{ grid-template-columns: 1fr; }}
    .viewer-side {{ border-left: none; border-top: 1px solid var(--border); }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>cofold-qc &nbsp;·&nbsp; Structural QC Report</h1>
    <div class="meta">AF3 / Boltz-2 / Chai-1 &nbsp;|&nbsp; Screening Report</div>
  </header>

  <section class="kpis">
    <div class="kpi"><div class="label">Total Models</div><div class="val">{len(records)}</div></div>
    <div class="kpi pass"><div class="label">Pass</div><div class="val">{counts['PASS']}</div></div>
    <div class="kpi warn"><div class="label">Warn</div><div class="val">{counts['WARN']}</div></div>
    <div class="kpi fail"><div class="label">Fail</div><div class="val">{counts['FAIL']}</div></div>
    <div class="kpi"><div class="label">3D Clashes</div><div class="val">{total_clashes}</div></div>
  </section>

  <section class="panel">
    <div class="panel-head">
      <h2>Confidence Summary</h2>
      <div class="filters" id="statusFilters">
        <button class="btn active" data-filter="ALL">All</button>
        <button class="btn" data-filter="PASS">Pass</button>
        <button class="btn" data-filter="WARN">Warn</button>
        <button class="btn" data-filter="FAIL">Fail</button>
      </div>
    </div>
    <table>
      <thead>
        <tr>
          <th>File</th><th>Model</th><th>pTM</th><th>ipTM</th><th>Score</th><th>Clash</th><th>Status</th><th>Reasons</th>
        </tr>
      </thead>
      <tbody id="qcBody"></tbody>
    </table>
  </section>

  <section class="panel">
    <div class="panel-head">
      <h2>3D Structure Inspection</h2>
      <div class="filters">
        <button class="btn active" id="colorChain">Color: Chain</button>
        <button class="btn" id="colorPlddt">Color: pLDDT</button>
      </div>
    </div>
    <div class="viewer-grid">
      <div id="viewer"></div>
      <div class="viewer-side">
        <div id="structList"></div>
        <div id="structStats" style="margin-top:14px;"></div>
        <div class="note">Drag to rotate · Scroll to zoom. Thresholds are configurable screening heuristics, not absolute biological truth.</div>
      </div>
    </div>
  </section>
</div>

<script>
const records = {records_json};
const structures = {structures_json};
let activeFilter = "ALL";
let activeStruct = 0;
let colorMode = "chain";

function fmt(v) {{ return v === null || v === undefined ? "—" : Number(v).toFixed(2); }}
function fmtClash(v) {{ return v === null || v === undefined ? "missing" : (v ? "YES" : "no"); }}

function renderTable() {{
  const tbody = document.getElementById("qcBody");
  const rows = records.filter(r => activeFilter === "ALL" || r.status === activeFilter);
  tbody.innerHTML = rows.map(r => `
    <tr>
      <td class="num">${{r.source_file}}</td>
      <td>${{r.model}}</td>
      <td class="num">${{fmt(r.ptm)}}</td>
      <td class="num">${{fmt(r.iptm)}}</td>
      <td class="num">${{fmt(r.overall_score)}}</td>
      <td class="num">${{fmtClash(r.has_clash)}}</td>
      <td><span class="badge ${{r.status}}">${{r.status}}</span></td>
      <td>${{r.reasons.join("; ")}}</td>
    </tr>
  `).join("");
}}

document.querySelectorAll("#statusFilters button").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll("#statusFilters button").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeFilter = btn.dataset.filter;
    renderTable();
  }});
}});

const viewer = $3Dmol.createViewer("viewer", {{ backgroundColor: "white" }});

function drawStructure() {{
  if (!structures.length) return;
  const s = structures[activeStruct];
  viewer.clear();
  viewer.addModel(s.pdb, "pdb");
  if (colorMode === "chain") {{
    viewer.setStyle({{ chain: "A" }}, {{ sphere: {{ radius: 0.9, color: "#0f4c81" }}, stick: {{ radius: 0.25, color: "#0f4c81" }} }});
    viewer.setStyle({{ chain: "B" }}, {{ sphere: {{ radius: 0.9, color: "#c25e00" }}, stick: {{ radius: 0.25, color: "#c25e00" }} }});
  }} else {{
    viewer.setStyle({{}}, {{
      sphere: {{ radius: 0.9, colorscheme: {{ prop: "b", gradient: "roygb", min: 50, max: 95 }} }},
      stick: {{ radius: 0.25, colorscheme: {{ prop: "b", gradient: "roygb", min: 50, max: 95 }} }}
    }});
  }}
  viewer.zoomTo();
  viewer.render();

  document.getElementById("structStats").innerHTML = `
    <div class="stat-row"><span>Chains</span><span>${{s.chains.join(", ")}}</span></div>
    <div class="stat-row"><span>Heavy atoms</span><span>${{s.atoms}}</span></div>
    <div class="stat-row"><span>Contacts (&le;5 Å)</span><span>${{s.contacts}}</span></div>
    <div class="stat-row"><span>Clashes (&lt;2 Å)</span><span>${{s.clashes}}</span></div>
    <div class="stat-row"><span>Min distance</span><span>${{s.min_dist ?? "—"}} Å</span></div>
    <div class="stat-row"><span>Mean pLDDT</span><span>${{s.mean_plddt ?? "—"}}</span></div>
  `;
}}

function renderStructList() {{
  const el = document.getElementById("structList");
  el.innerHTML = structures.map((s, idx) => `
    <div class="struct-item ${{idx === activeStruct ? "active" : ""}}" data-idx="${{idx}}">
      <span style="font-family: ui-monospace, monospace; font-size:12px;">${{s.name}}</span>
      <span class="badge ${{s.clashes > 0 ? "FAIL" : "PASS"}}">${{s.clashes > 0 ? s.clashes + " clash" : "clean"}}</span>
    </div>
  `).join("");
  el.querySelectorAll(".struct-item").forEach(item => {{
    item.addEventListener("click", () => {{
      activeStruct = Number(item.dataset.idx);
      renderStructList();
      drawStructure();
    }});
  }});
}}

document.getElementById("colorChain").addEventListener("click", () => {{
  colorMode = "chain";
  document.getElementById("colorChain").classList.add("active");
  document.getElementById("colorPlddt").classList.remove("active");
  drawStructure();
}});
document.getElementById("colorPlddt").addEventListener("click", () => {{
  colorMode = "plddt";
  document.getElementById("colorPlddt").classList.add("active");
  document.getElementById("colorChain").classList.remove("active");
  drawStructure();
}});

renderTable();
renderStructList();
drawStructure();
</script>
</body>
</html>
"""
    out.write_text(html, encoding="utf-8")
    return out
