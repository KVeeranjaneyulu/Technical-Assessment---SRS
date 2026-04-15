import argparse
import json

from app.core.pipeline import RagEvaluationPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="RAG Evaluation Tool")
    parser.add_argument("--data-dir", required=True, help="Path to folder containing .txt files")
    parser.add_argument("--question", required=True, help="Question to ask the indexed corpus")
    parser.add_argument("--top-k", type=int, default=3, help="Number of chunks to retrieve")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pipeline = RagEvaluationPipeline()
    response = pipeline.ask(data_dir=args.data_dir, question=args.question, top_k=args.top_k)
    print(json.dumps(response.model_dump(), indent=2))


if __name__ == "__main__":
    main()
