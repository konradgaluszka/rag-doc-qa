#!/usr/bin/env bash
set -euo pipefail

CLUSTER_NAME="rag"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

if ! command -v kind >/dev/null 2>&1; then
  echo "kind is required"
  exit 1
fi

if ! command -v kubectl >/dev/null 2>&1; then
  echo "kubectl is required"
  exit 1
fi

if ! kind get clusters | grep -qx "${CLUSTER_NAME}"; then
  kind create cluster --name "${CLUSTER_NAME}" --config "${ROOT_DIR}/scripts/dev/kind-config.yaml"
else
  echo "kind cluster ${CLUSTER_NAME} already exists"
fi

kubectl cluster-info --context "kind-${CLUSTER_NAME}" >/dev/null
echo "Cluster ${CLUSTER_NAME} is ready"
