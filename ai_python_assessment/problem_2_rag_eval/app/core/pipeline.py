from app.core.models import AskResponse
from app.evaluation.metrics import RagTriadEvaluator
from app.ingestion.chunker import RecursiveTextChunker
from app.ingestion.loader import TextFolderLoader
from app.llm.generator import AnswerGenerator
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import FaissVectorStore
from app.utils.citations import CitationBuilder


class RagEvaluationPipeline:
    def __init__(self) -> None:
        self.loader = TextFolderLoader()
        self.chunker = RecursiveTextChunker()
        self.embedding_model = EmbeddingModel()
        self.generator = AnswerGenerator()
        self.evaluator = RagTriadEvaluator()
        self.citation_builder = CitationBuilder()

    def ask(self, data_dir: str, question: str, top_k: int = 3) -> AskResponse:
        documents = self.loader.load(data_dir)
        chunks = self.chunker.split_documents(documents)
        embeddings = self.embedding_model.fit_transform([chunk.text for chunk in chunks])
        store = FaissVectorStore(embedding_dim=embeddings.shape[1])
        store.add(chunks, embeddings)

        query_embedding = self.embedding_model.transform([question])
        retrievals = store.search(query_embedding, top_k=top_k)

        answer = self.generator.generate(question, retrievals)
        metrics = self.evaluator.score(question, answer, retrievals)
        corrected_answer = None
        used_self_correction = False

        if metrics.faithfulness < 0.75:
            corrected_answer = self.generator.verify_against_context(answer, retrievals)
            metrics = self.evaluator.score(question, corrected_answer, retrievals)
            used_self_correction = True

        citations = self.citation_builder.build(retrievals)
        return AskResponse(
            question=question,
            answer=answer,
            corrected_answer=corrected_answer,
            used_self_correction=used_self_correction,
            metrics=metrics,
            citations=citations,
        )
