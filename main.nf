#!/usr/bin/env nextflow
/*
 * cfDNA QC workflow (Nextflow DSL2)
 * Synthetic data generation -> QC flagging/report.
 * Run: nextflow run main.nf
 * With container profile: nextflow run main.nf -profile docker
 */
nextflow.enable.dsl = 2

params.samples = 48
params.outdir  = 'results'

process GENERATE_SYNTHETIC_DATA {
    tag "synthetic-${params.samples}"
    publishDir "${params.outdir}", mode: 'copy'

    input:
    path script

    output:
    path 'synthetic_cfdna_qc.csv'

    script:
    """
    python3 ${script} --output synthetic_cfdna_qc.csv --samples ${params.samples}
    """
}

process CFDNA_QC {
    tag 'qc'
    publishDir "${params.outdir}", mode: 'copy'

    input:
    path qc_script
    path data
    path thresholds

    output:
    path 'sample_qc_flags.csv'
    path 'batch_summary.json'
    path 'qc_report.md'

    script:
    """
    python3 ${qc_script} --input ${data} --thresholds ${thresholds} --outdir .
    """
}

workflow {
    data = GENERATE_SYNTHETIC_DATA(
        Channel.fromPath("${projectDir}/scripts/generate_synthetic_data.py")
    )
    CFDNA_QC(
        Channel.fromPath("${projectDir}/scripts/cfdna_qc.py"),
        data,
        Channel.fromPath("${projectDir}/config/thresholds.json")
    )
}
