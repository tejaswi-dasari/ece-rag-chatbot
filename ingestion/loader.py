# This file reads your PDFs, splits them into chunks,
# converts them to numbers (vectors) and saves them to FAISS database

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

DOCS_PATH = Path("docs")
INDEX_PATH = Path("faiss_index")

def get_embeddings():
    # This converts text to numbers — FREE, no API key needed
    return HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"}
    )

def build_index():
    print("📄 Loading your PDF...")
    loader = DirectoryLoader(
        str(DOCS_PATH),
        glob="**/*.pdf",
        loader_cls=PyPDFLoader
    )
    documents = loader.load()
    print(f"   Loaded {len(documents)} pages!")

    print("✂️  Splitting into small chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = splitter.split_documents(documents)
    print(f"   Created {len(chunks)} chunks!")

    print("🔢 Converting chunks to numbers (first time takes 2-3 mins)...")
    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(chunks, embeddings)

    vectorstore.save_local(str(INDEX_PATH))
    print(f"✅ Done! Your database is ready with {len(chunks)} chunks!")
    return len(chunks)

def load_index():
    embeddings = get_embeddings()
    return FAISS.load_local(
        str(INDEX_PATH),
        embeddings,
        allow_dangerous_deserialization=True
    )

def ingest_single_file(file_path: str):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    embeddings = get_embeddings()

    if INDEX_PATH.exists():
        vectorstore = load_index()
        vectorstore.add_documents(chunks)
    else:
        vectorstore = FAISS.from_documents(chunks, embeddings)

    vectorstore.save_local(str(INDEX_PATH))
    print(f"✅ Added {len(chunks)} chunks from {file_path}")
    return len(chunks)

if __name__ == "__main__":
    build_index()