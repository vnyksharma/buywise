
import re
from pathlib import Path

from backend.rag.vector_store import add_knowledge


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCUMENTS_FOLDER = PROJECT_ROOT / "data" / "knowledge_docs"


def split_into_sections(content: str):
    sections = re.split(
        r"(?m)(?=^\d+\.\s+)",
        content
    )

    return [
        section.strip()
        for section in sections
        if section.strip()
    ]


def ingest_documents():
    files = list(DOCUMENTS_FOLDER.glob("*.txt"))

    if not files:
        print("No knowledge documents found.")
        return

    total_chunks = 0

    for file_path in files:
        print(f"\nReading: {file_path.name}")

        content = file_path.read_text(encoding="utf-8")
        sections = split_into_sections(content)

        for index, section in enumerate(sections, start=1):
            document_id = (
                f"guide_{file_path.stem}_{index}"
            )

            metadata = {
                "source": file_path.name,
                "document_type": "general_knowledge",
                "topic": section.split("\n", 1)[0][:100],
                "chunk_index": index
            }

            result = add_knowledge(
                document_id=document_id,
                content=section,
                metadata=metadata
            )

            print(
                f"Added section {index}: "
                f"{metadata['topic']} | {result['status']}"
            )

            total_chunks += 1

    print(f"\nDocument ingestion completed!")
    print(f"Total knowledge sections processed: {total_chunks}")


if __name__ == "__main__":
    ingest_documents()
