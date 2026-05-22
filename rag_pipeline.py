from groq import Groq
from vector_store import retrieve
from dotenv import load_dotenv
import os

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask(question: str):
    try:
        results = retrieve(question, top_k=5)
    except Exception as e:
        return {
            "answer": "⚠️ No news indexed yet! Please click **'Fetch & Index News'** in the sidebar first.",
            "sources": []
        }

    context_parts = []
    sources = []
    for i, (doc, meta) in enumerate(zip(
        results["documents"][0], results["metadatas"][0]
    )):
        context_parts.append(f"[{i+1}] {doc}")
        sources.append({
            "title": meta["title"],
            "url": meta["url"],
            "source": meta["source"]
        })

    context = "\n\n".join(context_parts)

    prompt = f"""You are a news assistant. Answer the user's question 
based ONLY on the news articles provided below. 
If the answer isn't in the articles, say "I don't have enough recent news on this."
Always mention which articles you used.

News Context:
{context}

Question: {question}
Answer:"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    return {
        "answer": response.choices[0].message.content,
        "sources": sources
    }