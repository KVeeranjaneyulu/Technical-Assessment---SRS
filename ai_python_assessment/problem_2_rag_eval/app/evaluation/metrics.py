import re
from collections import Counter

from app.core.models import MetricScores, RetrievalResult


class RagTriadEvaluator:
    STOPWORDS = {
        "the", "is", "a", "an", "to", "for", "of", "and", "in", "on", "what", "how", "should",
        "be", "are", "do", "does", "with", "it", "as", "by", "from", "that", "this", "when",
    }

    def score(self, question: str, answer: str, retrievals: list[RetrievalResult]) -> MetricScores:
        context = " ".join(item.chunk.text for item in retrievals)
        question_tokens = self._token_set(question)
        answer_tokens = self._token_set(answer)
        context_tokens = self._token_set(context)

        context_relevance = self._jaccard(question_tokens, context_tokens)
        answer_relevance = self._jaccard(question_tokens, answer_tokens)
        faithfulness = self._faithfulness(answer, context)

        return MetricScores(
            context_relevance=round(context_relevance, 3),
            faithfulness=round(faithfulness, 3),
            answer_relevance=round(answer_relevance, 3),
        )

    def _faithfulness(self, answer: str, context: str) -> float:
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", answer) if s.strip()]
        if not sentences:
            return 0.0
        overlaps = [self._containment(sentence, context) for sentence in sentences]
        return sum(overlaps) / len(overlaps)

    def _containment(self, sentence: str, context: str) -> float:
        sentence_counter = Counter(self._token_set(sentence))
        context_counter = Counter(self._token_set(context))
        if not sentence_counter:
            return 0.0
        overlap = sum(min(count, context_counter[token]) for token, count in sentence_counter.items())
        return overlap / max(sum(sentence_counter.values()), 1)

    def _token_set(self, text: str) -> set[str]:
        return {token for token in re.findall(r"[a-zA-Z0-9_]+", text.lower()) if token not in self.STOPWORDS}

    def _jaccard(self, left: set[str], right: set[str]) -> float:
        if not left or not right:
            return 0.0
        return len(left & right) / len(left | right)
