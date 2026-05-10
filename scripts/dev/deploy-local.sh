#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
NAMESPACE="${NAMESPACE:-rag}"
ENV_FILE="${ROOT_DIR}/.env"
SECRET_KEYS_FILE="${ROOT_DIR}/deploy/base/secret-keys.txt"
SECRET_NAME="rag-api-secrets"

if ! command -v kubectl >/dev/null 2>&1; then
  echo "kubectl is required"
  exit 1
fi

if [[ ! -f "${ENV_FILE}" ]]; then
  echo ".env file not found at ${ENV_FILE}"
  exit 1
fi

if [[ ! -f "${SECRET_KEYS_FILE}" ]]; then
  echo "secret keys file not found at ${SECRET_KEYS_FILE}"
  exit 1
fi

set -a
source "${ENV_FILE}"
set +a

secret_args=()
while IFS= read -r key || [[ -n "${key}" ]]; do
  [[ -z "${key}" || "${key}" == \#* ]] && continue

  value="${!key:-}"
  if [[ -z "${value}" ]]; then
    echo "${key} must be set in ${ENV_FILE}"
    exit 1
  fi

  secret_args+=(--from-literal="${key}=${value}")
done < "${SECRET_KEYS_FILE}"

if [[ ${#secret_args[@]} -eq 0 ]]; then
  echo "no secret keys configured in ${SECRET_KEYS_FILE}"
  exit 1
fi

kubectl get namespace "${NAMESPACE}" >/dev/null 2>&1 || kubectl create namespace "${NAMESPACE}"
kubectl -n "${NAMESPACE}" create secret generic "${SECRET_NAME}" \
  "${secret_args[@]}" \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -k "${ROOT_DIR}/deploy/overlays/local"
kubectl -n "${NAMESPACE}" rollout restart deployment/rag-api
kubectl -n "${NAMESPACE}" rollout restart deployment/rag-worker
kubectl -n "${NAMESPACE}" rollout status deployment/rag-api --timeout=180s
kubectl -n "${NAMESPACE}" rollout status deployment/rag-worker --timeout=180s

echo "Deployment applied"
echo "API service: http://localhost:8000/health"
echo "API service details: kubectl -n ${NAMESPACE} get svc rag-api"
echo "Qdrant service: kubectl -n ${NAMESPACE} get svc qdrant"
