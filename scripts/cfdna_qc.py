#!/usr/bin/env python3
"""
cfDNA QC summary: flag samples against configurable thresholds and
summarise pass/warn/fail by batch. Standard library only.

Input CSV columns: sample_id, batch, total_reads, on_target_rate,
duplicate_rate, median_insert_size, mean_coverage, variants_called
Outputs: per-sample flags CSV, batch summary JSON, Markdown report.
"""
import argparse, csv, json, statistics, sys
from collections import defaultdict
from pathlib import Path

DEFAULT_THRESHOLDS = {
    "min_total_reads": 1_000_000, "min_on_target_rate": 0.65,
    "max_duplicate_rate": 0.50, "min_median_insert_size": 120,
    "max_median_insert_size": 220, "min_mean_coverage": 300,
}
NUMERIC = ["total_reads", "on_target_rate", "duplicate_rate",
           "median_insert_size", "mean_coverage", "variants_called"]

def load_thresholds(path):
    t = dict(DEFAULT_THRESHOLDS)
    if path:
        t.update(json.loads(Path(path).read_text()))
    return t

def flag_sample(row, t):
    """Return (status, reasons). FAIL = any hard threshold missed."""
    reasons = []
    if row["total_reads"] < t["min_total_reads"]: reasons.append("low_reads")
    if row["on_target_rate"] < t["min_on_target_rate"]: reasons.append("low_on_target")
    if row["duplicate_rate"] > t["max_duplicate_rate"]: reasons.append("high_duplicates")
    if not t["min_median_insert_size"] <= row["median_insert_size"] <= t["max_median_insert_size"]:
        reasons.append("insert_size_out_of_range")
    if row["mean_coverage"] < t["min_mean_coverage"]: reasons.append("low_coverage")
    if len(reasons) >= 2: return "FAIL", reasons
    if reasons: return "WARN", reasons
    return "PASS", reasons

def read_rows(path):
    with Path(path).open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows: raise ValueError("input CSV has no data rows")
    missing = [c for c in ["sample_id", "batch"] + NUMERIC if c not in rows[0]]
    if missing: raise ValueError(f"missing columns: {', '.join(missing)}")
    for r in rows:
        for c in NUMERIC: r[c] = float(r[c])
    return rows

def summarise(flagged):
    batches = defaultdict(list)
    for r in flagged: batches[r["batch"]].append(r)
    summary = {}
    for batch, rows in sorted(batches.items()):
        counts = {s: sum(r["status"] == s for r in rows) for s in ("PASS", "WARN", "FAIL")}
        summary[batch] = {
            "samples": len(rows), **counts,
            "pass_rate": round(counts["PASS"] / len(rows), 3),
            "median_coverage": round(statistics.median(r["mean_coverage"] for r in rows), 1),
            "median_on_target_rate": round(statistics.median(r["on_target_rate"] for r in rows), 3),
        }
    return summary

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--thresholds", help="JSON file overriding default thresholds")
    ap.add_argument("--outdir", default="results")
    args = ap.parse_args(argv)
    try:
        rows = read_rows(args.input)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr); return 1
    thresholds = load_thresholds(args.thresholds)
    flagged = []
    for r in rows:
        status, reasons = flag_sample(r, thresholds)
        flagged.append({**r, "status": status, "reasons": ";".join(reasons)})
    out = Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
    with (out / "sample_qc_flags.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flagged[0])); w.writeheader(); w.writerows(flagged)
    summary = summarise(flagged)
    (out / "batch_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    lines = ["# cfDNA QC report (synthetic data)", "",
             "| Batch | Samples | PASS | WARN | FAIL | Pass rate | Median coverage |",
             "|---|---|---|---|---|---|---|"]
    for b, s in summary.items():
        lines.append(f"| {b} | {s['samples']} | {s['PASS']} | {s['WARN']} | {s['FAIL']} "
                     f"| {s['pass_rate']:.0%} | {s['median_coverage']} |")
    fails = [r for r in flagged if r["status"] == "FAIL"]
    lines += ["", "## Failed samples", ""]
    lines += [f"- {r['sample_id']} ({r['batch']}): {r['reasons']}" for r in fails] or ["- None"]
    (out / "qc_report.md").write_text("\n".join(lines) + "\n")
    print(f"{len(flagged)} samples: "
          + ", ".join(f"{s}={sum(r['status']==s for r in flagged)}" for s in ("PASS","WARN","FAIL"))
          + f" -> {out}/")
    return 0

if __name__ == "__main__":
    sys.exit(main())
