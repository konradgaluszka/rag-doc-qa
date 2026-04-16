from __future__ import annotations


def has_sufficient_evidence(candidates: list[dict]) -> bool:
    if not candidates:
        return False
    best = max(candidate['score'] for candidate in candidates)
    return best >= 0.35
