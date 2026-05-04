import logging

def setup_telemetry() -> None:
    logging.basicConfig(level=logging.INFO)
    logging.info("Telemetry: local mode (no GCP credentials required)")
