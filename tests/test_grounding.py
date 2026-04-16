from app.qa.grounding import has_sufficient_evidence


def test_grounding_requires_reasonable_score() -> None:
    assert has_sufficient_evidence([{'score': 0.5, 'payload': {'text': 'x'}}])
    assert not has_sufficient_evidence([{'score': 0.2, 'payload': {'text': 'x'}}])
