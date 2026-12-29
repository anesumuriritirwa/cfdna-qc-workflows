#!/usr/bin/env python3
"""Generate deterministic synthetic cfDNA QC metrics (no real sample data)."""
import argparse, csv, random
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", default="data/synthetic_cfdna_qc.csv")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    rows = []
    for i in range(1, args.samples + 1):
        batch = f"B{(i - 1) // 12 + 1}"
        # A few deliberately poor samples so QC flagging is demonstrable.
        poor = i in {7, 23, 41}
        rows.append({
            "sample_id": f"SYN{i:03d}", "batch": batch,
            "total_reads": rng.randint(400_000, 900_000) if poor else rng.randint(2_000_000, 6_000_000),
            "on_target_rate": round(rng.uniform(0.35, 0.55) if poor else rng.uniform(0.72, 0.95), 3),
            "duplicate_rate": round(rng.uniform(0.55, 0.8) if poor else rng.uniform(0.08, 0.4), 3),
            "median_insert_size": rng.randint(90, 120) if poor else rng.randint(140, 185),
            "mean_coverage": round(rng.uniform(80, 250) if poor else rng.uniform(600, 2500), 1),
            "variants_called": rng.randint(0, 8) if poor else rng.randint(15, 120),
        })
    out = Path(args.output); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"Wrote {len(rows)} synthetic samples to {out}")

if __name__ == "__main__":
    main()
