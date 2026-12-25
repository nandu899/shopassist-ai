from pathlib import Path
import chromadb


ROOT = Path(__file__).resolve().parents[1]

client = chromadb.PersistentClient(
    path=str(ROOT / "vectorstore")
)

collection = client.get_or_create_collection(
    name="shopassist_policies"
)

for file in (ROOT / "knowledge").glob("*.md"):

    collection.upsert(
        ids=[file.stem],
        documents=[
            file.read_text(encoding="utf-8")
        ],
        metadatas=[
            {"source": file.name}
        ]
    )

    print("Ingested:", file.name)