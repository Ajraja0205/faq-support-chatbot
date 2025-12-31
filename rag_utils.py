# rag_utils.py
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# Load your documents (replace with your file/path)
with open("modules.json", "r", encoding="utf-8") as f:
    documents = json.load(f)

# Initialize Hugging Face embedding model
embed_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Create FAISS index
dim = embed_model.get_sentence_embedding_dimension()
index = faiss.IndexFlatL2(dim)

# Embed all documents and add to FAISS index
doc_embeddings = embed_model.encode(documents, convert_to_numpy=True)
index.add(doc_embeddings)

def embed_text(text):
    """
    Converts a text string into a numerical embedding using Hugging Face model.
    """
    return embed_model.encode(text, convert_to_numpy=True)

def retrieve_chunks(question, top_k=3):
    """
    Retrieve top_k most relevant document chunks for the given question.
    """
    q_emb = embed_text(question)
    scores, indices = index.search(np.array([q_emb]), top_k)
    chunks = [documents[i] for i in indices[0]]
    # Deduplicate chunks
    unique_chunks = list(dict.fromkeys(chunks))
    return unique_chunks
