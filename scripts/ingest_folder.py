from __future__ import annotations

import argparse
from pathlib import Path

from app.core.services import build_api_services, build_worker_services


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('folder')
    args = parser.parse_args()
    api_services = build_api_services()
    worker_services = build_worker_services()
    jobs = api_services.ingestion_api.submit_folder(Path(args.folder))
    processed = 0
    while worker_services.ingestion_worker.run_once():
        processed += 1
    print({'queued_jobs': len(jobs), 'processed_jobs': processed})


if __name__ == '__main__':
    main()
