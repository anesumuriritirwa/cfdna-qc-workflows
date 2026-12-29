# Snakemake workflow: synthetic data -> QC flags -> report
# Run: snakemake --cores 1
# Dry run: snakemake -n

rule all:
    input:
        "results/sample_qc_flags.csv",
        "results/batch_summary.json",
        "results/qc_report.md"

rule generate_synthetic_data:
    output:
        "data/synthetic_cfdna_qc.csv"
    shell:
        "python3 scripts/generate_synthetic_data.py --output {output}"

rule cfdna_qc:
    input:
        data="data/synthetic_cfdna_qc.csv",
        thresholds="config/thresholds.json"
    output:
        flags="results/sample_qc_flags.csv",
        summary="results/batch_summary.json",
        report="results/qc_report.md"
    shell:
        "python3 scripts/cfdna_qc.py --input {input.data} "
        "--thresholds {input.thresholds} --outdir results"
