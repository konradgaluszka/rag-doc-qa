#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
NAMESPACE="${NAMESPACE:-rag}"

if ! command -v kubectl >/dev/null 2>&1; then
  echo "kubectl is required"
  exit 1
fi

kubectl get namespace "${NAMESPACE}" >/dev/null 2>&1 || kubectl create namespace "${NAMESPACE}"
kubectl apply -f "${ROOT_DIR}/deploy/secrets-template.yaml"
kubectl apply -k "${ROOT_DIR}/deploy/overlays/local"

echo "Deployment applied"
echo "API service: http://localhost:8000/health"
echo "API service details: kubectl -n ${NAMESPACE} get svc rag-api"
echo "Qdrant service: kubectl -n ${NAMESPACE} get svc qdrant"
