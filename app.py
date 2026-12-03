from pathlib import Path

import streamlit as st

from src.chunker import chunk_pages
from src.generator import stream_answer
from src.loader import load_document
from src.vectorstore import add_chunks, list_sources

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="Doc Q&A", page_icon="📄")
st.title("📄 Ask your documents")

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- Sidebar: upload and choose a document ----------
with st.sidebar:
    st.header("1. Add a document")
    uploaded = st.file_uploader("Upload a PDF or TXT file", type=["pdf", "txt"])

    if uploaded and st.button("Process file"):
        name = Path(uploaded.name).name          # strip any folder parts
        path = DATA_DIR / name
        path.write_bytes(uploaded.getbuffer())   # save the file in data/

        with st.spinner("Reading and indexing... (first time can be slow)"):
            pages = load_document(str(path))
            if not pages:
                st.error("No text found. This may be a scanned PDF.")
            else:
                count = add_chunks(chunk_pages(pages))
                st.success(f"Added {count} chunks from {name}")

    st.header("2. Choose a document")
    sources = list_sources()
    choice = st.selectbox("Search in", ["All documents"] + sources)

    if st.button("Clear chat"):
        st.session_state.messages = []

source = None if choice == "All documents" else choice

# ---------- Show earlier messages ----------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Sources"):
                for s in msg["sources"]:
                    st.write(f"**{s['source']}, page {s['page']}** (score {s['score']})")
                    st.caption(s["text"][:300] + "...")

# ---------- Chat box ----------
question = st.chat_input("Ask a question about your document")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        if not sources:
            answer, hits = "Please upload and process a file first.", []
            st.markdown(answer)
        else:
            pieces, hits = stream_answer(question, source=source)
            answer = st.write_stream(pieces)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": hits}
    )
    st.rerun()