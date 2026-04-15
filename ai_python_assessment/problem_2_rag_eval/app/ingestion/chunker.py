from app.core.models import DocumentChunk


class RecursiveTextChunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100) -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = ["\n\n", "\n", ". ", " "]

    def split_documents(self, documents: dict[str, str]) -> list[DocumentChunk]:
        chunks: list[DocumentChunk] = []
        for source_file, text in documents.items():
            chunks.extend(self._split_single_document(source_file, text))
        return chunks

    def _split_single_document(self, source_file: str, text: str) -> list[DocumentChunk]:
        windows: list[DocumentChunk] = []
        cursor = 0
        chunk_index = 0
        while cursor < len(text):
            end = min(cursor + self.chunk_size, len(text))
            window_text = text[cursor:end]
            split_at = self._best_split(window_text)
            real_end = cursor + split_at
            final_text = text[cursor:real_end].strip()
            if final_text:
                windows.append(
                    DocumentChunk(
                        chunk_id=f"{source_file}::chunk_{chunk_index}",
                        source_file=source_file,
                        text=final_text,
                        start_char=cursor,
                        end_char=real_end,
                    )
                )
                chunk_index += 1
            if real_end >= len(text):
                break
            cursor = max(real_end - self.chunk_overlap, cursor + 1)
        return windows

    def _best_split(self, text: str) -> int:
        for separator in self.separators:
            idx = text.rfind(separator)
            if idx > int(len(text) * 0.5):
                return idx + len(separator)
        return len(text)
