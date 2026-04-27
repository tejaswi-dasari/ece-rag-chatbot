import json
import asyncio
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain.memory import ConversationBufferMemory
from retrieval.chain import build_chain
from ingestion.loader import ingest_single_file, INDEX_PATH

app = FastAPI(title="ECE RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

sessions: dict = {}

def get_memory(session_id: str):
    if session_id not in sessions:
        sessions[session_id] = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
    return sessions[session_id]

class ChatRequest(BaseModel):
    question: str
    session_id: str = "default"
    top_k: int = 4

def load_index_safe():
    try:
        from ingestion.loader import load_index
        return load_index()
    except:
        return None

@app.get("/health")
def health():
    if INDEX_PATH.exists():
        vs = load_index_safe()
        return {"status": "ok", "docs_loaded": vs.index.ntotal if vs else 0}
    return {"status": "ok", "docs_loaded": 0}

@app.post("/chat")
def chat(req: ChatRequest):
    memory = get_memory(req.session_id)
    chain = build_chain(memory)
    result = chain.invoke({"question": req.question})
    sources = [
        {
            "source": doc.metadata.get("source", "unknown").split("/")[-1],
            "page": doc.metadata.get("page", "?"),
            "snippet": doc.page_content[:300]
        }
        for doc in result["source_documents"]
    ]
    return {"answer": result["answer"], "sources": sources}

@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    async def generate():
        memory = get_memory(req.session_id)
        chain = build_chain(memory)
        result = chain.invoke({"question": req.question})
        answer = result["answer"]
        sources = [
            {
                "source": doc.metadata.get("source", "?").split("/")[-1],
                "page": doc.metadata.get("page", "?"),
                "snippet": doc.page_content[:300]
            }
            for doc in result["source_documents"]
        ]
        for word in answer.split():
            yield f"data: {json.dumps({'type': 'token', 'text': word + ' '})}\n\n"
            await asyncio.sleep(0.02)
        yield f"data: {json.dumps({'type': 'sources', 'sources': sources})}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    tmp_path = f"/tmp/{file.filename}"
    with open(tmp_path, "wb") as f:
        f.write(await file.read())
    chunks = ingest_single_file(tmp_path)
    return {"status": "ok", "chunks": chunks, "file": file.filename}