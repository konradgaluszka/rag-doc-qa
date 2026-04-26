#!/usr/bin/env bash
set -euo pipefail

CLUSTER_NAME="rag"
IMAGE_NAME="${IMAGE_NAME:-rag-doc-qa:local}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

if ! command -v kind >/dev/null 2>&1; then
  echo "kind is required"
  exit 1
fi

kind load docker-image "${IMAGE_NAME}" --name "${CLUSTER_NAME}"
