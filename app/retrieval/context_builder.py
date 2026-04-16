from __future__ import annotations


def deduplicate_candidates(candidates: list[dict], top_k: int) -> list[dict]:
    seen: set[str] = set()
    selected: list[dict] = []
    for candidate in candidates:
        text = candidate['payload']['text']
        signature = text[:160]
        if signature in seen:
            continue
        seen.add(signature)
        selected.append(candidate)
        if len(selected) >= top_k:
            break
    return selected
