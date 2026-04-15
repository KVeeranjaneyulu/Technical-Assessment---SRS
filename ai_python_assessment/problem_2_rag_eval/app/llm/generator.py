from collections import Counter
import re

from app.core.models import RetrievalResult


class AnswerGenerator:
    STOPWORDS = {
        "the", "is", "a", "an", "to", "for", "of", "and", "in", "on", "what", "how", "should",
        "be", "are", "do", "does", "with", "it", "as", "by", "from", "that", "this", "when",
    }

    def generate(self, question: str, retrievals: list[RetrievalResult]) -> str:
        keywords = self._keywords(question)
        ranked_sentences: list[tuple[float, str]] = []
        for retrieval in retrievals:
            sentences = re.split(r"(?<=[.!?])\s+", retrieval.chunk.text)
            for sentence in sentences:
                lowered = sentence.lower()
                overlap = sum(1 for token in keywords if token in lowered)
                if overlap == 0:
                    continue
                ranked_sentences.append((overlap + retrieval.score, sentence.strip()))

        if not ranked_sentences:
            return "I could not find enough grounded context to answer confidently from the retrieved documents."

        best_sentences = [text for _, text in sorted(ranked_sentences, reverse=True)[:3]]
        answer = " ".join(best_sentences)
        return answer[:800]

    def verify_against_context(self, draft_answer: str, retrievals: list[RetrievalResult]) -> str:
        context = " ".join(retrieval.chunk.text for retrieval in retrievals)
        verified_sentences: list[str] = []
        for sentence in re.split(r"(?<=[.!?])\s+", draft_answer):
            normalized_sentence = sentence.strip()
            if not normalized_sentence:
                continue
            if normalized_sentence[:80].lower() in context.lower() or self._token_overlap(normalized_sentence, context) >= 0.45:
                verified_sentences.append(normalized_sentence)

        if verified_sentences:
            return " ".join(verified_sentences)
        return "After self-checking, the answer was reduced because parts of the draft were not sufficiently grounded in the retrieved context."

    def _keywords(self, text: str) -> list[str]:
        tokens = re.findall(r"[a-zA-Z0-9_]+", text.lower())
        return [token for token in tokens if token not in self.STOPWORDS]

    def _token_overlap(self, sentence: str, context: str) -> float:
        sent_counter = Counter(self._keywords(sentence))
        context_counter = Counter(self._keywords(context))
        if not sent_counter:
            return 0.0
        overlap = sum(min(count, context_counter[token]) for token, count in sent_counter.items())
        return overlap / max(sum(sent_counter.values()), 1)
