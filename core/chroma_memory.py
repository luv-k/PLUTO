import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = "pluto_chroma"
COLLECTION_NAME = "session_summaries"

client = chromadb.PersistentClient(path=CHROMA_PATH)
embedding_fn = embedding_functions.DefaultEmbeddingFunction()

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding_fn
)

def store_summary(summary: str, session_id: int, created_at: str):
    collection.add(
        documents=[summary],
        metadatas=[{"session_id": session_id, "created_at": created_at}],
        ids=[f"session_{session_id}"]
    )

def search_relevant(query: str, n_results: int = 3) -> list[str]:
    if collection.count() == 0:
        return []
    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count())
    )
    return results["documents"][0] if results["documents"] else []

def delete_all():
    ids = collection.get()["ids"]
    if ids:
        collection.delete(ids=ids)