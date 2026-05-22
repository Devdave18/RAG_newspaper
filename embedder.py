# embedder.py
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

def get_embedder():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

def chunk_articles(articles: list):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, chunk_overlap=50
    )
    docs = []
    for article in articles:
        chunks = splitter.split_text(article["content"])
        for chunk in chunks:
            docs.append({
                "text": chunk,
                "metadata": {
                    "title": article["title"],
                    "url": article["url"],
                    "source": article["source"],
                    "published_at": article["published_at"]
                }
            })
    return docs