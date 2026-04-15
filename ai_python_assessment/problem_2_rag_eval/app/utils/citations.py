from app.core.models import Citation, RetrievalResult


class CitationBuilder:
    def build(self, retrievals: list[RetrievalResult]) -> list[Citation]:
        citations: list[Citation] = []
        for item in retrievals:
            citations.append(
                Citation(
                    chunk_id=item.chunk.chunk_id,
                    source_file=item.chunk.source_file,
                    preview=item.chunk.text[:180].replace("\n", " "),
                )
            )
        return citations
