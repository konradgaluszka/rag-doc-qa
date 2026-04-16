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
- FastAPI service, Docker, and tests

## Quick start

1. Copy `.env.example` to `.env`.
2. Start Qdrant and the API:
   ```bash
   docker compose up --build
   ```
3. Ingest the sample docs:
   ```bash
   curl -X POST http://localhost:8000/ingest/folder      -H 'Content-Type: application/json'      -d '{"folder_path":"./data/sample_docs","recursive":true}'
   ```
4. Query the API:
   ```bash
   curl -X POST http://localhost:8000/query      -H 'Content-Type: application/json'      -d '{"question":"What are the password reset requirements?","debug":true}'
   ```

## Notes

- Default answer generation uses a mock provider that returns grounded text from retrieved context. Set `LLM_PROVIDER=openai` and provide `OPENAI_API_KEY` to use the OpenAI provider.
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
