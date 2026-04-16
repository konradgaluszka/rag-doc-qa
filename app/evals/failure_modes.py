from __future__ import annotations

from app.retrieval.diagnostics import detect_failure_modes


def inspect_candidates(candidates: list[dict]) -> list[str]:
    return detect_failure_modes(candidates)
