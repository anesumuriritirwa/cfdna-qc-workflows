FROM python:3.12-slim
WORKDIR /pipeline
COPY scripts/ scripts/
COPY config/ config/
ENTRYPOINT ["python3", "scripts/cfdna_qc.py"]
