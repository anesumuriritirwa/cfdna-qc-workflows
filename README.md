# cfDNA QC workflows

Personal portfolio project by Anesu Muriritirwa (Dec 2026). A small,
reproducible QC workflow for targeted cfDNA sequencing metrics, built to
demonstrate Python data handling plus the same pipeline expressed in both
**Nextflow (DSL2)** and **Snakemake**. All data are **synthetic** — no real
sample or patient data.

## What it does
1. Generates deterministic synthetic per-sample QC metrics (48 samples,
   4 batches, 3 deliberately poor samples): total reads, on-target rate,
   duplicate rate, median insert size, mean coverage, variants called.
2. Flags each sample PASS / WARN / FAIL against configurable thresholds
   (`config/thresholds.json`): FAIL = 2+ thresholds missed, WARN = 1.
3. Writes per-sample flags (CSV), per-batch summary (JSON) and a Markdown
   QC report with pass rates, median coverage and failed-sample reasons.

## Run it
Python only (standard library, no dependencies):
```bash
python3 scripts/generate_synthetic_data.py
python3 scripts/cfdna_qc.py --input data/synthetic_cfdna_qc.csv \
    --thresholds config/thresholds.json --outdir results
python3 -m unittest discover -s tests -v
```
Snakemake:
```bash
snakemake --cores 1            # add -n for a dry run / DAG check
```
Nextflow:
```bash
nextflow run main.nf                       # local executor
nextflow run main.nf -profile docker       # containerised (Dockerfile included)
nextflow run main.nf -profile conda        # environment.yml
nextflow run main.nf --samples 96 --outdir results-96
```

## Example output
48 samples: PASS=45, WARN=0, FAIL=3 — the 3 planted poor samples are
flagged with reasons (low reads, low on-target, high duplicates, insert
size out of range, low coverage). See `results/qc_report.md`.

## Design notes
- Thresholds are config, not code, so a lab can retune without editing scripts.
- Input validation fails loudly on missing columns/empty files.
- Unit tests cover PASS/WARN/FAIL logic and batch aggregation.
- Same logic in three entry points (CLI, Snakemake rules, Nextflow
  processes/channels) to compare workflow-manager idioms: Snakemake infers
  the DAG from file rules; Nextflow wires explicit channels between processes.

## Scope / limitations
Synthetic metrics only; thresholds are illustrative, not clinical cut-offs.
Next steps would be real Picard/samtools metric ingestion, per-sample
parallelisation with scatter/gather, and CI.
