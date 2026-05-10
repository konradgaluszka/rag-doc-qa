# RAG Document Q&A Assistant

Production-oriented Python RAG service that ingests PDF and Markdown, performs chunking, embeddings, vector search, metadata filtering, reranking, grounded answering, and citations.

## Features

- PDF and Markdown ingestion
- Section-aware and page-aware chunking
- Embeddings with Sentence Transformers
- Vector search with Qdrant
- Metadata filtering
- Cross-encoder reranking
- Citation grounding
- Retrieval diagnostics and failure-mode hints
- FastAPI API plus a separate ingestion worker, Docker, and tests

## Quick start

1. Copy `.env.example` to `.env`.
2. Start Qdrant and the API:
   ```bash
   docker compose up --build
   ```
3. Ingest the sample docs:
   ```bash
   curl -X POST http://localhost:8000/ingest/folder \
     -H 'Content-Type: application/json' \
     -d '{"folder_path":"./data/sample_docs","recursive":true}'
   ```
   The response contains queued `job_id` values. Inspect a job with:
   ```bash
   curl http://localhost:8000/ingestion/jobs/<job_id>
   ```
4. Query the API:
   ```bash
   curl -X POST http://localhost:8000/query      -H 'Content-Type: application/json'      -d '{"question":"What are the password reset requirements?","debug":true}'
   ```

## Local Kubernetes

Milestone 1 Kubernetes deployment files live under `deploy/`, with helper scripts in `scripts/dev/`.

Prerequisites:

- `docker`
- `kind`
- `kubectl`

Bootstrap and deploy:

```bash
./scripts/dev/cluster-up.sh
./scripts/dev/build-image.sh
./scripts/dev/load-image.sh
./scripts/dev/deploy-local.sh
```

The local Kubernetes scripts always target the `rag` kind cluster.

Once deployed, the API is exposed on:

```bash
http://localhost:8000/health
```

Useful commands:

```bash
kubectl -n rag get pods
kubectl -n rag get svc
kubectl -n rag logs deploy/rag-api
kubectl -n rag logs deploy/rag-worker
./scripts/dev/cluster-down.sh
```

## Notes

- The standard app configuration uses `LLM_PROVIDER=openai`.
- `scripts/dev/deploy-local.sh` reads secret values from the repo `.env` file and syncs the keys listed in [deploy/base/secret-keys.txt](/Users/konradgaluszka/Projects/learning_ai/rag-doc-qa/deploy/base/secret-keys.txt:1) into the `rag-api-secrets` Kubernetes secret in namespace `rag`.
- Ingestion is asynchronous. `POST /ingest/files` and `POST /ingest/folder` return queued job IDs, and `rag-worker` performs parsing, chunking, embedding, and indexing out of band.
- The project is designed so you can swap the parser, vector store, or model providers later.
- Retrieval diagnostics surface likely failure modes such as low-confidence retrieval and duplicate chunk crowding.

## Core failure modes covered

- bad chunk boundaries
- parser extraction noise
- embedding miss
- filter over-restriction
- similar-but-not-answering chunks
- citation mismatch
- low-confidence retrieval
- duplicate chunk crowding
