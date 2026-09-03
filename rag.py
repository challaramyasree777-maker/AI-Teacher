import chromadb
import uuid
from sentence_transformers import SentenceTransformer


embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection(
    name="learning_material"
)


def chunk_text(text, chunk_size=1200):
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]

        if chunk.strip():
            chunks.append(chunk)

    return chunks


def add_document(text):
    chunks = chunk_text(text)

    if not chunks:
        return

    embeddings = embedding_model.encode(chunks).tolist()

    ids = [f"chunk_{uuid.uuid4().hex}" for _ in chunks]

    collection.add(
        documents=chunks,
        embeddings=embeddings,
        ids=ids
    )


def search_material(query, number=5):
    query_embedding = embedding_model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=number
    )

    documents = results.get("documents", [[]])[0]

    return "\n\n".join(documents)