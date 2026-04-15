from dataclasses import dataclass

from pydantic import BaseModel, Field


@dataclass(slots=True)
class DocumentChunk:
    chunk_id: str
    source_file: str
    text: str
    start_char: int
    end_char: int


@dataclass(slots=True)
class RetrievalResult:
    chunk: DocumentChunk
    score: float


class AskRequest(BaseModel):
    data_dir: str
    question: str = Field(min_length=3)
    top_k: int = Field(default=3, ge=1, le=10)


class MetricScores(BaseModel):
    context_relevance: float = Field(ge=0.0, le=1.0)
    faithfulness: float = Field(ge=0.0, le=1.0)
    answer_relevance: float = Field(ge=0.0, le=1.0)


class Citation(BaseModel):
    chunk_id: str
    source_file: str
    preview: str


class AskResponse(BaseModel):
    question: str
    answer: str
    corrected_answer: str | None = None
    used_self_correction: bool
    metrics: MetricScores
    citations: list[Citation]
