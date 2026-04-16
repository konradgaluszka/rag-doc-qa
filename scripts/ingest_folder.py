from __future__ import annotations

import argparse
from pathlib import Path

from app.main import build_services


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('folder')
    args = parser.parse_args()
    services = build_services()
    documents, chunks = services.loader.load_folder(Path(args.folder))
    services.indexer.index_chunks(chunks)
    print({'documents': len(documents), 'chunks': len(chunks)})


if __name__ == '__main__':
    main()
