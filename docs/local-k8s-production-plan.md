# Local Kubernetes Productionization Plan

## Goal

Evolve this repo from a single-process local prototype into a production-style deployment that runs fully on local Kubernetes on macOS and uses:

- Kubernetes
- Qdrant
- Kafka
- PostgreSQL
- S3-compatible object storage
- Prometheus
- Grafana

The target is not "true enterprise scale" on a laptop. The target is a production-shaped architecture with the same boundaries, operational patterns, and failure modes we would expect in a real environment.

## Scope

This plan assumes:

- local Kubernetes on macOS
- Qdrant remains the vector database
- Kafka is used for asynchronous ingestion and event flow
- S3 is emulated in-cluster using MinIO
- PostgreSQL stores application metadata and job state
- Prometheus and Grafana provide metrics and dashboards

This plan does not yet assume:

- multi-region deployment
- external identity provider integration
- external secret manager
- managed cloud services

## Recommended Local Platform

Preferred local setup:

- `colima` or Docker Desktop
- `kind` for local Kubernetes
- `helm` for third-party charts
- `kustomize` or Helm for our app manifests

Why:

- `kind` is predictable and lightweight for local iteration
- Helm gives the shortest path for Qdrant, Kafka, Postgres, MinIO, Prometheus, and Grafana

Alternative:

- `k3d` is also reasonable if startup speed matters more than strict Kubernetes parity

## Target Architecture

### Core services

- `rag-api`
  - serves query and ingestion APIs
  - validates requests
  - reads document/job metadata from Postgres
  - reads vectors from Qdrant
  - calls OpenAI for answer synthesis
- `rag-worker`
  - consumes ingestion jobs from Kafka
  - downloads source files from S3
  - parses, chunks, embeds, and indexes content
  - writes document/chunk metadata to Postgres
  - upserts vectors into Qdrant
- `rag-scheduler` or in-app background publisher
  - optional separate component for retries, cleanup, reindex jobs

### Infrastructure services

- `postgres`
  - source of truth for application metadata
- `qdrant`
  - vector search
- `kafka`
  - ingestion and workflow events
- `minio`
  - S3-compatible blob/object storage
- `prometheus`
  - metrics collection
- `grafana`
  - dashboards

### Logical flow

1. Client uploads document or requests folder/file ingestion.
2. API stores the original file in MinIO.
3. API writes ingestion job metadata to Postgres.
4. API publishes ingestion event to Kafka.
5. Worker consumes event.
6. Worker fetches file from MinIO.
7. Worker parses, chunks, embeds, and indexes.
8. Worker writes status/result metadata to Postgres.
9. Query API reads retrieval metadata, queries Qdrant, reranks, and synthesizes answer.
10. Metrics and logs are emitted throughout the flow.

## Proposed Repository Shape

```text
docs/
  local-k8s-production-plan.md
deploy/
  base/
    namespace.yaml
    api-deployment.yaml
    api-service.yaml
    worker-deployment.yaml
    configmap.yaml
    secrets-template.yaml
    ingress.yaml
  overlays/
    local/
      kustomization.yaml
helmfile.yaml or charts/
scripts/
  dev/
    cluster-up.sh
    cluster-down.sh
    bootstrap-infra.sh
    load-sample-data.sh
app/
  api/
  core/
  ingestion/
  llm/
  retrieval/
  workers/
```

## Application Changes Required

### 1. Split API and worker responsibilities

Current state:

- ingestion is synchronous in `app/api/routes_ingest.py`
- parsing, embedding, and Qdrant upsert happen inline

Target state:

- `rag-api` accepts upload/job request
- `rag-api` persists job and publishes Kafka event
- `rag-worker` performs ingestion asynchronously

Changes:

- add `app/workers/` package
- introduce job payload schemas
- add worker entrypoint separate from FastAPI app
- move ingestion orchestration out of API route

### 2. Add PostgreSQL as the operational database

Current state:

- document information is reconstructed from Qdrant payloads
- no persistent ingestion jobs, job statuses, tenant model, or audit trail

Target state:

- Postgres stores:
  - documents
  - document versions
  - ingestion jobs
  - ingestion events
  - upload metadata
  - future auth/tenant metadata

Recommended libraries:

- `sqlalchemy`
- `alembic`
- `psycopg[binary]`

### 3. Add S3-compatible object storage

Current state:

- uploads are written to local disk via `upload_dir`

Target state:

- originals stored in MinIO bucket
- worker reads from MinIO
- API stores object key and metadata in Postgres

Recommended libraries:

- `boto3`

For local Kubernetes:

- use `minio` Helm chart
- expose admin console only locally

### 4. Add Kafka-based ingestion pipeline

Current state:

- no event bus

Target state:

- API publishes `document.ingest.requested`
- worker consumes and processes
- worker emits `document.ingest.completed` or `document.ingest.failed`

Recommended libraries:

- `confluent-kafka`

Why:

- stronger production reputation than purely Python async clients
- good path if later running against managed Kafka

Platform recommendation:

- `Strimzi` operator if we want a production-shaped Kafka deployment
- `Bitnami Kafka` if we want simpler local bootstrap

Recommendation for this project:

- start with Bitnami for simplicity
- move to Strimzi only if operator-based Kafka management matters for learning goals

### 5. Improve configuration model

Current state:

- one config object in `app/core/config.py`
- suitable for local single-process runtime

Target state:

- explicit config sections for:
  - API
  - worker
  - Postgres
  - Kafka
  - MinIO/S3
  - Qdrant
  - OpenAI
  - observability

Changes:

- add env vars for Kafka bootstrap servers, topic names, Postgres DSN, S3 bucket, MinIO endpoint, etc.
- separate API and worker settings where needed

### 6. Add observability

Current state:

- minimal logging only

Target state:

- Prometheus metrics
- structured JSON logs
- request IDs
- ingestion job metrics
- Qdrant/OpenAI latency metrics
- worker lag/failure metrics

Recommended libraries:

- `prometheus-fastapi-instrumentator` or `prometheus_client`
- `opentelemetry-sdk`
- `opentelemetry-instrumentation-fastapi`
- `opentelemetry-instrumentation-requests` or HTTP client instrumentation as needed
- `python-json-logger` or `structlog`

### 7. Add health/readiness endpoints

Current state:

- basic health route only

Target state:

- `liveness`: process is alive
- `readiness`: dependencies reachable and app ready

Readiness should validate:

- Postgres connection
- Kafka producer/consumer initialization
- Qdrant connectivity
- MinIO bucket reachability

### 8. Add security boundaries

Current state:

- no real auth model
- no role separation

Target state:

- auth at ingress or API layer
- admin-only ingestion endpoints
- separate internal worker service account
- network policies between services
- secrets via Kubernetes Secrets

For local cluster:

- keep auth minimal at first
- still design code so auth can be added without route rewrites

### 9. Add lifecycle and idempotency controls

Target state:

- ingestion jobs are retryable
- document versioning is explicit
- repeated ingestion of the same object can be deduplicated
- chunk upserts are deterministic

Notes:

- point IDs are already deterministic in Qdrant
- document-level deduplication still needs to be designed

## What Stays vs What Changes

### Keep

- `FastAPI`
- `qdrant-client`
- `pydantic` / `pydantic-settings`
- `openai`
- current chunking/retrieval/answering modules as the functional core

### Add

- `sqlalchemy`
- `alembic`
- `psycopg[binary]`
- `boto3`
- `confluent-kafka`
- `prometheus-fastapi-instrumentator` or `prometheus_client`
- `opentelemetry-*`
- `python-json-logger` or `structlog`

### Possibly change later

- local in-process embedding/reranking may eventually move to dedicated worker pools or model-serving pods
- sync FastAPI routes may move to async only where external I/O dominates

## Kubernetes Layout

### Namespace

- `rag`

### Deployments / StatefulSets

- `rag-api` Deployment
- `rag-worker` Deployment
- `postgres` StatefulSet or Helm release
- `qdrant` StatefulSet or Helm release
- `kafka` StatefulSet or Helm release
- `minio` StatefulSet or Helm release
- `prometheus` Deployment/StatefulSet via chart
- `grafana` Deployment via chart

### Storage

Use persistent volumes for:

- Postgres data
- Qdrant storage
- Kafka broker data
- MinIO object data
- Prometheus TSDB if you want metrics across restarts

For local cluster:

- hostPath-backed dynamic provisioner is acceptable

### Networking

- ClusterIP for internal services
- optional Ingress for API and Grafana
- no direct external exposure for Postgres, Kafka, or Qdrant by default

## Helm / Infra Recommendations

### Qdrant

- use official Qdrant Helm chart if possible
- single-node is acceptable locally
- still mount persistent storage

### PostgreSQL

Recommended local choice:

- Bitnami PostgreSQL Helm chart

More production-shaped future choice:

- CloudNativePG operator

### Kafka

Recommended local choice:

- Bitnami Kafka chart in KRaft mode

More production-shaped future choice:

- Strimzi operator

### S3

Recommended:

- MinIO Helm chart

### Monitoring

Recommended:

- `kube-prometheus-stack` for Prometheus + Grafana

## Proposed Milestones

### Milestone 1: Kubernetes bootstrap

Deliverables:

- local `kind` cluster bootstrap script
- namespace
- app image build and push/load into local cluster
- API deployed on Kubernetes
- Qdrant deployed on Kubernetes

Exit criteria:

- API starts in cluster
- query path works against in-cluster Qdrant

### Milestone 2: Postgres and MinIO

Deliverables:

- Postgres deployment
- MinIO deployment
- app config for Postgres and S3
- upload flow writes to MinIO
- document/job metadata stored in Postgres

Exit criteria:

- uploads persist in MinIO
- metadata persists in Postgres

### Milestone 3: Kafka and worker split

Deliverables:

- worker process
- ingestion topic(s)
- API publishes jobs
- worker consumes and indexes

Exit criteria:

- ingestion is asynchronous
- retries are possible
- job status visible from API

### Milestone 4: Monitoring and operational maturity

Deliverables:

- Prometheus metrics
- Grafana dashboards
- structured logs
- readiness/liveness

Exit criteria:

- ingestion and query latency visible in Grafana
- failure counts visible
- service readiness gates Kubernetes rollout correctly

### Milestone 5: Security and resilience

Deliverables:

- auth stub or ingress-based auth
- Kubernetes Secrets
- network policies
- retry and dead-letter behavior for failed ingestion jobs

Exit criteria:

- internal services are not unnecessarily exposed
- failed ingestion jobs are observable and recoverable

## Initial Database Model

Suggested initial tables:

- `documents`
- `document_versions`
- `ingestion_jobs`
- `ingestion_job_events`
- `objects`

Suggested minimum fields:

- document ID
- source filename
- S3 object key
- checksum
- content type
- current status
- created at / updated at
- error message

## Initial Kafka Topics

- `document.ingest.requested`
- `document.ingest.completed`
- `document.ingest.failed`

Optional later:

- `document.reindex.requested`
- `document.deleted`

## Metrics To Add Early

### API

- request count
- request latency
- request errors
- query latency
- OpenAI latency
- OpenAI token usage
- retrieval candidate count
- retrieval score distributions

### Worker

- ingestion jobs started/completed/failed
- ingestion duration
- parse failures
- embed latency
- Qdrant upsert latency
- Kafka consumer lag

### Infrastructure

- Postgres availability
- Qdrant availability
- Kafka broker availability
- MinIO availability

## Suggested Dashboards
- Overview
- API latency / error dashboard
- ingestion pipeline dashboard
- Kafka lag dashboard
- Qdrant health and query latency dashboard
- OpenAI usage/cost dashboard

## Risks / Constraints On Local macOS

- Kafka and Prometheus can be memory-heavy
- local persistent volumes are less realistic than cloud storage classes
- model downloads can dominate startup time
- a single-node cluster hides many real production networking and scheduling issues

Mitigations:

- run smaller replica counts locally
- keep Kafka to one broker for local dev
- keep Prometheus retention short
- pre-pull model images or cache Hugging Face downloads via mounted volume if needed

## Recommended First Implementation Sequence

1. Add Kubernetes manifests and local cluster bootstrap scripts.
2. Deploy API + Qdrant first without changing app behavior.
3. Add Postgres and move document/job metadata there.
4. Add MinIO and move uploads out of local disk.
5. Split ingestion into worker + Kafka.
6. Add Prometheus/Grafana instrumentation.
7. Add readiness, retries, and security boundaries.

## Open Questions To Review

- Do we want `kind` or `k3d` as the local Kubernetes baseline? Let's use whichever is simpler
- Do we want `Bitnami Kafka` or `Strimzi` for the learning target? Let's use bitnami
- Do we want `Bitnami PostgreSQL` first, or go directly to `CloudNativePG`? Let's use bitnami
- Should ingestion uploads happen through the API only, or also via direct MinIO pre-signed uploads later? Through API only
- Do we want one repo to contain both app code and all deployment manifests, or keep infra in a sibling repo? Keep all in one repo

## Proposed Immediate Next Step

After review, implement Milestone 1 only:

- add `deploy/` manifests
- add local cluster bootstrap scripts
- deploy API and Qdrant into local Kubernetes
- verify current query flow works before introducing Postgres, Kafka, or MinIO
