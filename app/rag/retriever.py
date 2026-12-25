from pathlib import Path
import chromadb

ROOT = Path(__file__).resolve().parents[2]


def retrieve_policies(question: str):

    client = chromadb.PersistentClient(
        path=str(ROOT / "vectorstore")
    )

    collection = client.get_collection(
        name="shopassist_policies"
    )

    count = collection.count()

    if not count:
        return []

    result = collection.query(
        query_texts=[question],
        n_results=min(3, count)
    )

    matches = []

    for document, metadata, distance in zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0]
    ):

        matches.append({
            "content": document,
            "source": metadata["source"],
            "distance": distance
        })

    return matches