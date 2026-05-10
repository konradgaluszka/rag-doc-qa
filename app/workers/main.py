from __future__ import annotations

import logging
import time

from app.core.services import build_worker_services

logger = logging.getLogger(__name__)


def main() -> None:
    services = build_worker_services()
    logger.info('Worker started')
    while True:
        handled = services.ingestion_worker.run_once()
        if not handled:
            time.sleep(services.settings.worker_poll_interval_seconds)


if __name__ == '__main__':
    main()
