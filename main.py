# main.py
from fastapi import FastAPI
from pydantic import BaseModel
from rag_utils import retrieve_chunks

app = FastAPI(title="RAG Chatbot with Hugging Face")

class Question(BaseModel):
    question: str

@app.get("/")
async def root():
    return {"message": "RAG Chatbot is running! Use POST /ask to query."}

@app.post("/ask")
async def ask_faq(q: Question):
    try:
        chunks = retrieve_chunks(q.question)
        answer = "\n\n".join(chunks)
        return {"question": q.question, "answer": answer}
    except Exception as e:
        return {"error": str(e)}
