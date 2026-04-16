from __future__ import annotations


def summarize_retrieval(candidates: list[dict], filters_applied: bool) -> dict:
    return {
        'candidate_count': len(candidates),
        'filters_applied': filters_applied,
        'vector_scores': [round(c['score'], 4) for c in candidates],
        'rerank_scores': [round(c.get('rerank_score', 0.0), 4) for c in candidates],
        'failure_modes': detect_failure_modes(candidates),
    }


def detect_failure_modes(candidates: list[dict]) -> list[str]:
    failure_modes: list[str] = []
    if not candidates:
        failure_modes.append('no_results')
        return failure_modes
    if max(c['score'] for c in candidates) < 0.35:
        failure_modes.append('low_confidence_retrieval')
    texts = [c['payload']['text'][:120] for c in candidates]
    if len(texts) != len(set(texts)):
        failure_modes.append('duplicate_chunk_crowding')
    if any(len(c['payload']['text']) < 80 for c in candidates):
        failure_modes.append('bad_chunk_boundaries')
    return failure_modes
