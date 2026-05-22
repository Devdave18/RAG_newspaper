import chromadb
import uuid
from embedder import get_embedder, chunk_articles

client = chromadb.PersistentClient(path="./chroma_db")

def build_vector_store(articles: list):
    collection = client.get_or_create_collection("news_articles")
    embedder = get_embedder()
    docs = chunk_articles(articles)

    texts      = [d["text"] for d in docs]
    embeddings = embedder.embed_documents(texts)
    ids        = [str(uuid.uuid4()) for _ in range(len(texts))]
    metadatas  = [d["metadata"] for d in docs]

    collection.upsert(
        ids=ids, embeddings=embeddings,
        documents=texts, metadatas=metadatas
    )
    print(f"✅ Stored {len(texts)} chunks in ChromaDB")


def retrieve(query: str, top_k: int = 5):
    collection = client.get_collection("news_articles")
    embedder = get_embedder()
    query_embedding = embedder.embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )
    return results