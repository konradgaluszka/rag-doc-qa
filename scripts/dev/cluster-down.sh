#!/usr/bin/env bash
set -euo pipefail

CLUSTER_NAME="rag"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

if ! command -v kind >/dev/null 2>&1; then
  echo "kind is required"
  exit 1
fi

if kind get clusters | grep -qx "${CLUSTER_NAME}"; then
  kind delete cluster --name "${CLUSTER_NAME}"
else
  echo "kind cluster ${CLUSTER_NAME} does not exist"
fi
