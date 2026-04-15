from app.core.pipeline import RagEvaluationPipeline


def test_pipeline_returns_citations() -> None:
    pipeline = RagEvaluationPipeline()
    response = pipeline.ask(
        data_dir="data/sample_docs",
        question="How should customer PII be handled?",
        top_k=2,
    )
    assert response.question == "How should customer PII be handled?"
    assert len(response.citations) >= 1
    assert 0.0 <= response.metrics.faithfulness <= 1.0
