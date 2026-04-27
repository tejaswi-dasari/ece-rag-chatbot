# This is the chat interface — what users see in the browser
# Streamlit lets us build a web app using only Python
# No HTML or CSS knowledge needed!

import streamlit as st
import requests
import json
import time
import os
from pathlib import Path

st.set_page_config(
    page_title="ECE Doc Assistant",
    page_icon="📡",
    layout="wide"
)

API_URL = os.getenv("API_URL", "http://localhost:8000")

# Custom styling
st.markdown("""
<style>
  #MainMenu, footer { visibility: hidden; }
  .source-card {
    background: #f8f9fa;
    border-left: 3px solid #4A90D9;
    padding: 10px 14px;
    border-radius: 0 6px 6px 0;
    font-size: 13px;
    margin: 4px 0;
  }
</style>
""", unsafe_allow_html=True)

# Session state remembers things between page reruns
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = f"user_{int(time.time())}"
if "indexed_docs" not in st.session_state:
    st.session_state.indexed_docs = []

# ── Sidebar ──────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📂 Your Documents")

    uploaded_files = st.file_uploader(
        "Upload technical PDFs",
        type=["pdf", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for f in uploaded_files:
            if f.name not in st.session_state.indexed_docs:
                with st.spinner(f"Indexing {f.name}..."):
                    try:
                        res = requests.post(
                            f"{API_URL}/ingest",
                            files={"file": (f.name, f.read(), "application/pdf")},
                            timeout=120
                        )
                        if res.status_code == 200:
                            data = res.json()
                            st.session_state.indexed_docs.append(f.name)
                            st.success(f"✓ {f.name} — {data.get('chunks')} chunks indexed")
                        else:
                            st.error(f"Error indexing {f.name}")
                    except Exception as e:
                        st.error(f"Cannot reach API: {e}")

    if st.session_state.indexed_docs:
        st.markdown("**Indexed:**")
        for doc in st.session_state.indexed_docs:
            st.markdown(f"- 📄 `{doc}`")

    st.divider()
    show_sources = st.toggle("Show source citations", value=True)

    if st.button("🗑️ Clear chat"):
        st.session_state.messages = []
        st.rerun()

# ── Main chat area ────────────────────────────────────
st.markdown("## 📡 ECE Technical Document Assistant")
st.caption("Upload a datasheet or manual, then ask anything about it.")

# Show previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and show_sources and msg.get("sources"):
            with st.expander(f"📎 {len(msg['sources'])} source(s)"):
                for src in msg["sources"]:
                    st.markdown(f"""<div class="source-card">
                        <strong>📄 {src['source']} — Page {src.get('page','?')}</strong><br>
                        <em>"{src['snippet'][:250]}..."</em>
                    </div>""", unsafe_allow_html=True)

# Chat input at the bottom
if prompt := st.chat_input("Ask about your document..."):

    if not st.session_state.indexed_docs:
        st.warning("⚠️ Upload a PDF first using the sidebar!")
        st.stop()

    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get and stream assistant response
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""
        sources = []

        try:
            # Streaming response — words appear one by one
            with requests.post(
                f"{API_URL}/chat/stream",
                json={
                    "question": prompt,
                    "session_id": st.session_state.session_id
                },
                stream=True,
                timeout=60
            ) as response:
                for line in response.iter_lines():
                    if line:
                        decoded = line.decode("utf-8")
                        if decoded.startswith("data: "):
                            chunk = json.loads(decoded[6:])
                            if chunk["type"] == "token":
                                full_response += chunk["text"]
                                placeholder.markdown(full_response + "▌")
                            elif chunk["type"] == "sources":
                                sources = chunk["sources"]
                            elif chunk["type"] == "done":
                                break
            placeholder.markdown(full_response)

        except Exception:
            # Fallback if streaming fails
            try:
                res = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "question": prompt,
                        "session_id": st.session_state.session_id
                    },
                    timeout=60
                ).json()
                full_response = res["answer"]
                sources = res.get("sources", [])
                # Simulate streaming for better UX
                words = full_response.split()
                streamed = ""
                for i, word in enumerate(words):
                    streamed += word + " "
                    if i % 4 == 0:
                        placeholder.markdown(streamed + "▌")
                        time.sleep(0.02)
                placeholder.markdown(full_response)
            except Exception as e:
                full_response = f"❌ Error: {e}"
                placeholder.markdown(full_response)

        # Show sources
        if show_sources and sources:
            with st.expander(f"📎 {len(sources)} source(s) used"):
                for src in sources:
                    st.markdown(f"""<div class="source-card">
                        <strong>📄 {src['source']} — Page {src.get('page','?')}</strong><br>
                        <em>"{src['snippet'][:250]}..."</em>
                    </div>""", unsafe_allow_html=True)

    # Save to chat history
    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response,
        "sources": sources
    })