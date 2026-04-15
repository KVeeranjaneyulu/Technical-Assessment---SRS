from pathlib import Path


class TextFolderLoader:
    def load(self, data_dir: str) -> dict[str, str]:
        base_dir = Path(data_dir)
        if not base_dir.exists():
            raise FileNotFoundError(f"Data directory not found: {data_dir}")

        documents: dict[str, str] = {}
        for path in sorted(base_dir.glob("*.txt")):
            documents[path.name] = path.read_text(encoding="utf-8")
        if not documents:
            raise ValueError("No .txt documents found in data directory.")
        return documents
