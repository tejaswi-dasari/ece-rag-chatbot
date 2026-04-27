# ECE Technical Document Assistant (RAG Chatbot)

A production-ready AI chatbot that answers questions from technical documents
like IC datasheets, microcontroller manuals, and research papers.
Built using Retrieval-Augmented Generation (RAG) architecture.

---

# What it does
- Upload any technical PDF (datasheets, manuals, research papers)
- Ask questions in plain English
- Get accurate answers with exact page citations
- Remembers full conversation history
- Streams answers word by word (like ChatGPT)

---

# Architecture

```
PDF → Chunking → Embeddings → FAISS Vector DB
                                      ↓
User Question → Embed → Similarity Search → Top 4 Chunks → Groq LLaMA3 → Answer + Sources
```

---

# Tech Stack

| Component | Technology |
|---|---|
| Vector Database | FAISS |
| Embeddings | HuggingFace all-MiniLM-L6-v2 |
| LLM | Groq LLaMA3 (free) |
| Framework | LangChain |
| Backend | FastAPI |
| Frontend | Streamlit |
| Language | Python 3.11 |

---

# Project Structure

```
ece-rag-chatbot/
├── docs/              ← PDF documents
├── faiss_index/       ← Vector database (auto-generated)
├── ingestion/
│   └── loader.py      ← PDF loading + chunking + embeddings
├── retrieval/
│   └── chain.py       ← RAG chain with memory
├── api/
│   └── main.py        ← FastAPI backend with streaming
├── ui/
│   └── app.py         ← Streamlit chat UI
└── requirements.txt
```

---

# How to run locally

# 1. Clone the repo
```bash
git clone https://github.com/tejaswi-dasari/ece-rag-chatbot.git
cd ece-rag-chatbot
```

# 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
```

# 3. Install dependencies
```bash
pip install -r requirements.txt
pip install langchain-groq
```

# 4. Set up API keys
Create a `.env` file:
```
GROQ_API_KEY=your-groq-key-here
```

#  5. Add your PDF to the docs/ folder

# 6. Build the vector index
```bash
python -m ingestion.loader
```

# 7. Start the backend (Terminal 1)
```bash
uvicorn api.main:app --reload --port 8000
```

# 8. Start the UI (Terminal 2)
```bash
streamlit run ui/app.py
```

Visit `http://localhost:8501` 🎉

---

# Example Questions
- "What is the maximum SPI clock frequency?"
- "How many GPIO pins does the ESP32 have?"
- "What wireless protocols does ESP32 support?"
- "What is the CPU frequency of ESP32?"
- "How does the ESP32 WiFi work?"

---

# Key Features

- Domain specific — Built for ECE engineers, tested on ESP32 Technical Reference Manual (688 pages)
- Source citations — Every answer shows the exact document and page number used
- Conversation memory — Remembers previous questions in the chat session
- Streaming responses** — Words appear one by one for better user experience
- PDF upload — Upload any new document through the UI without restarting

---

# What I learned

- RAG (Retrieval-Augmented Generation) architecture
- Vector databases and text embeddings
- LangChain framework for LLM applications
- FastAPI backend development
- Streamlit UI development
- Docker containerization
- MLOps best practices

---

# Author

Tejaswi Dasari
ECE (B.Tech) + Computer Science (MS) 
Targeting ML Engineer / AI Engineer roles in USA

[![GitHub](https://img.shields.io/badge/GitHub-tejaswi--dasari-black?logo=github)](https://github.com/tejaswi-dasari)