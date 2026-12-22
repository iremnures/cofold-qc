nextflow.enable.dsl = 2

params.input_glob = "${projectDir}/../data/samples/*.json"
params.outdir     = "${projectDir}/../results"
params.iptm_pass  = 0.75
params.iptm_warn  = 0.60

process CHECK_CONFIDENCE {
    tag "${json_file.baseName}"

    input:
    path json_file

    output:
    path "${json_file.baseName}.qc.json"

    script:
    """
    cofold-qc check "${json_file}" \
        --iptm-pass ${params.iptm_pass} \
        --iptm-warn ${params.iptm_warn} \
        --format json > "${json_file.baseName}.qc.json"
    """
}

process MERGE_SUMMARY {
    publishDir "${params.outdir}", mode: 'copy'

    input:
    path qc_files

    output:
    path "qc_summary.csv"

    script:
    """
    python3 - << 'PY'
import csv, json, glob

rows = []
for f in sorted(glob.glob("*.qc.json")):
    rows.extend(json.load(open(f, encoding="utf-8")))

with open("qc_summary.csv", "w", newline="", encoding="utf-8") as out:
    writer = csv.writer(out)
    writer.writerow(["source_file", "model", "ptm", "iptm", "overall_score", "has_clash", "status", "reasons"])
    for r in rows:
        writer.writerow([
            r["source_file"], r["model"], r["ptm"], r["iptm"],
            r["overall_score"], r["has_clash"], r["status"], "; ".join(r["reasons"])
        ])
PY
    """
}

workflow {
    json_ch = Channel.fromPath(params.input_glob, checkIfExists: true)
    checked_ch = CHECK_CONFIDENCE(json_ch)
    MERGE_SUMMARY(checked_ch.collect())
}
