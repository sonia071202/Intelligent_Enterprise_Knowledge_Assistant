"""Streamlit frontend for KnowLoom."""
import hashlib
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

import streamlit as st

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

# Try direct imports first, then fallback to relative imports
try:
    from insight_scope.models.embeddings.embedding_manager import EmbeddingManager
    from insight_scope.models.embeddings.vector_store import VectorStore
    from insight_scope.models.llm.rag_pipeline import RAGPipeline
    from insight_scope.utils.preprocessing.document_loader import DocumentLoader
    from insight_scope.config.config import RAW_DATA_DIR
except ImportError:
    # Fallback to relative imports for Streamlit Cloud
    from models.embeddings.embedding_manager import EmbeddingManager
    from models.embeddings.vector_store import VectorStore
    from models.llm.rag_pipeline import RAGPipeline
    from utils.preprocessing.document_loader import DocumentLoader
    from config.config import RAW_DATA_DIR


st.set_page_config(
    page_title="KnowLoom - Document Intelligence Workspace",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "rag_pipeline" not in st.session_state:
        st.session_state.rag_pipeline = RAGPipeline()
    if "processed_uploads" not in st.session_state:
        st.session_state.processed_uploads = set()
    if "queued_prompt" not in st.session_state:
        st.session_state.queued_prompt = ""


def get_prompt_template(prompt_style: str) -> str:
    templates = {
        "Standard": """
        You are an intelligent enterprise assistant. Use the provided context to answer the question.
        If the answer is not in the context, say "I don't have enough information."

        Context: {context}

        Question: {query}

        Answer:
        """,
        "Formal Corporate": """
        You are a professional corporate assistant. Provide a formal, detailed response based on the context.
        Use professional business language and maintain a corporate tone.
        If the information is not in the context, clearly state that the data is not available.

        Context: {context}

        Question: {query}

        Answer:
        """,
        "Analyst Summary": """
        You are a data analyst. Analyze the provided context and give a structured summary with key insights.
        Include relevant metrics and trends if available. Be objective and data-driven.
        If the data is insufficient, acknowledge the limitations.

        Context: {context}

        Question: {query}

        Analysis:
        """,
        "Concise Bullets": """
        You are a concise information assistant. Provide a bullet-point response with only the most essential information.
        Be direct and brief. Each bullet should contain a single key point.
        If the information is not available, simply state "Insufficient data" as a single bullet.

        Context: {context}

        Question: {query}

        Key Points:
        """,
    }
    return templates[prompt_style]


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Manrope:wght@400;500;600;700;800&display=swap');

        :root {
            --paper: #f6efe4;
            --ink: #1d2f31;
            --ink-soft: #4b5f62;
            --teal: #0f766e;
            --sand: #e8dcc8;
            --card: rgba(255, 252, 247, 0.72);
            --line: rgba(29, 47, 49, 0.14);
            --shadow: 0 24px 44px rgba(21, 37, 40, 0.12);
        }

        html, body, [class*="css"] {
            font-family: 'Manrope', sans-serif;
            color: var(--ink);
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 18% 14%, rgba(15, 118, 110, 0.15), transparent 34%),
                radial-gradient(circle at 88% 16%, rgba(230, 194, 127, 0.22), transparent 36%),
                linear-gradient(160deg, #f9f4ec 0%, #f4ecdf 55%, #f3eadb 100%);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f3e7d4 0%, #eadbc5 100%);
            border-right: 1px solid var(--line);
        }

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: #2f4a4d;
        }

        .hero-wrap {
            border: 1px solid var(--line);
            background: linear-gradient(145deg, rgba(255, 252, 247, 0.9), rgba(246, 237, 223, 0.7));
            border-radius: 20px;
            padding: 1.4rem 1.6rem;
            box-shadow: var(--shadow);
            position: relative;
            overflow: hidden;
            animation: rise 560ms ease-out both;
        }

        .hero-wrap::after {
            content: "";
            position: absolute;
            width: 220px;
            height: 220px;
            right: -70px;
            top: -80px;
            border-radius: 999px;
            background: radial-gradient(circle, rgba(15, 118, 110, 0.28), transparent 70%);
            pointer-events: none;
        }

        .hero-kicker {
            display: inline-block;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            font-size: 0.75rem;
            font-weight: 700;
            color: var(--teal);
            margin-bottom: 0.25rem;
        }

        .hero-title {
            font-family: 'Fraunces', serif;
            font-size: clamp(1.9rem, 2.4vw, 3rem);
            line-height: 1.12;
            margin: 0.1rem 0 0.4rem;
            color: #173437;
        }

        .hero-subtitle {
            margin: 0;
            max-width: 76ch;
            color: var(--ink-soft);
            font-size: 1.02rem;
        }

        .stats-card {
            background: var(--card);
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 0.9rem 1rem;
            box-shadow: 0 12px 30px rgba(21, 37, 40, 0.08);
            animation: rise 720ms ease-out both;
        }

        .stats-label {
            font-size: 0.72rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #4d686b;
            margin: 0;
        }

        .stats-value {
            font-family: 'Fraunces', serif;
            font-size: 1.7rem;
            color: #123739;
            margin: 0.1rem 0 0;
        }

        .suggestion-note {
            margin-top: 0.35rem;
            margin-bottom: 0.4rem;
            color: #3a575b;
            font-size: 0.9rem;
            font-weight: 600;
        }

        [data-testid="stChatMessage"] {
            background: rgba(255, 252, 248, 0.82);
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 0.5rem 0.7rem;
            box-shadow: 0 10px 28px rgba(20, 37, 39, 0.07);
            margin-bottom: 0.8rem;
            animation: rise 420ms ease-out both;
        }

        [data-testid="stChatInput"] {
            border-radius: 14px;
            border: 1px solid rgba(12, 88, 81, 0.22);
            box-shadow: 0 12px 24px rgba(20, 37, 39, 0.08);
            background: rgba(255, 251, 246, 0.88);
        }

        .sidebar-brand {
            border: 1px solid rgba(34, 64, 66, 0.18);
            border-radius: 16px;
            padding: 0.9rem 1rem;
            margin-bottom: 0.7rem;
            background: rgba(255, 250, 242, 0.64);
            box-shadow: 0 8px 20px rgba(20, 37, 39, 0.08);
        }

        .sidebar-brand h2 {
            font-family: 'Fraunces', serif;
            font-weight: 700;
            font-size: 1.35rem;
            margin: 0 0 0.15rem;
            color: #173437;
        }

        .sidebar-brand p {
            margin: 0;
            font-size: 0.9rem;
            color: #37565a;
        }

        .sidebar-section {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.11em;
            color: #38565a;
            margin-top: 1.1rem;
            margin-bottom: 0.4rem;
            font-weight: 700;
        }

        @keyframes rise {
            from {
                opacity: 0;
                transform: translateY(16px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def has_documents(vector_store: VectorStore) -> bool:
    try:
        return bool(vector_store.has_documents())
    except Exception:
        if vector_store.db_type == "chroma":
            try:
                return vector_store.collection.count() > 0
            except Exception:
                return False
        if vector_store.db_type == "faiss":
            return os.path.exists(vector_store.index_path) and os.path.getsize(vector_store.index_path) > 100
        return False


def get_document_count(vector_store: VectorStore) -> int:
    try:
        if vector_store.db_type == "chroma":
            return int(vector_store.collection.count())
        if vector_store.db_type == "faiss":
            return len(vector_store.metadata.get("documents", []))
    except Exception:
        return 0
    return 0


def render_sources(sources: List[Dict[str, Any]], title: str = "Evidence Trail") -> None:
    if not sources:
        return

    with st.expander(title):
        for index, source in enumerate(sources, start=1):
            metadata = source.get("metadata", {})
            source_name = metadata.get("title", metadata.get("source", "Unknown"))
            page = metadata.get("page")
            source_text = source.get("text", "No text available.")
            source_score = source.get("score")
            score_display = f"{float(source_score):.4f}" if source_score is not None else "N/A"
            location = f" · Page {page}" if page is not None else ""

            st.markdown(f"**Source {index}: {source_name}{location}**")
            st.caption(f"Retrieval similarity: {score_display}")
            st.write(source_text)
            if index < len(sources):
                st.divider()


def process_uploaded_document(uploaded_file: Any) -> None:
    file_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(file_bytes).hexdigest()
    if file_hash in st.session_state.processed_uploads:
        st.info(f"{uploaded_file.name} has already been indexed in this session.")
        return

    # Use a sanitized, hash-prefixed filename to avoid path traversal and collisions.
    safe_name = Path(uploaded_file.name).name.replace(" ", "_")
    save_dir = Path(RAW_DATA_DIR)
    save_dir.mkdir(parents=True, exist_ok=True)
    file_path = save_dir / f"{file_hash[:12]}_{safe_name}"
    file_path.write_bytes(file_bytes)

    with st.spinner("Processing and indexing document..."):
        loader = DocumentLoader()
        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            chunks = loader.load_pdf(str(file_path))
        elif suffix == ".txt":
            chunks = loader.load_text(str(file_path))
        elif suffix == ".docx":
            chunks = loader.load_docx(str(file_path))
        else:
            st.error("Unsupported file type.")
            return

        if not chunks:
            st.warning("No readable content was extracted from this document.")
            return

        vector_store = VectorStore()
        known_hashes = {
            item.get("metadata", {}).get("file_hash")
            for item in vector_store.metadata.get("documents", [])
        }
        if file_hash in known_hashes:
            st.session_state.processed_uploads.add(file_hash)
            st.info(f"{uploaded_file.name} is already present in the knowledge base.")
            return

        for chunk in chunks:
            chunk_metadata = chunk.setdefault("metadata", {})
            chunk_metadata["title"] = uploaded_file.name
            chunk_metadata["source"] = uploaded_file.name
            chunk_metadata["file_hash"] = file_hash

        embedding_manager = EmbeddingManager()
        texts = [chunk["text"] for chunk in chunks]
        embeddings = embedding_manager.generate_embeddings(texts)

        vector_store.add_documents(chunks, embeddings)
        st.session_state.processed_uploads.add(file_hash)
        st.success(f"Indexed {len(chunks)} chunks from {uploaded_file.name}.")


def render_library(vector_store: VectorStore) -> None:
    """Show the files currently represented in the searchable index."""
    documents = vector_store.metadata.get("documents", [])
    grouped = {}
    for item in documents:
        metadata = item.get("metadata", {})
        name = metadata.get("title") or metadata.get("source") or "Untitled document"
        entry = grouped.setdefault(name, {"chunks": 0, "pages": set(), "type": metadata.get("file_type", "file")})
        entry["chunks"] += 1
        if metadata.get("page") is not None:
            entry["pages"].add(metadata["page"])

    with st.expander(f"Knowledge library · {len(grouped)} files", expanded=False):
        if not grouped:
            st.info("Your library is empty. Upload a PDF, TXT, or DOCX file to get started.")
            return
        for name, details in sorted(grouped.items()):
            page_note = f", {len(details['pages'])} pages represented" if details["pages"] else ""
            st.markdown(f"**{name}**")
            st.caption(f"{details['type'].upper()} · {details['chunks']} searchable passages{page_note}")


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <h2>KnowLoom</h2>
                <p>Your documents, connected to clear answers.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<p class="sidebar-section">Response Lens</p>', unsafe_allow_html=True)
        prompt_style = st.selectbox(
            "Select response style",
            ["Standard", "Formal Corporate", "Analyst Summary", "Concise Bullets"],
            label_visibility="collapsed",
        )
        st.session_state.rag_pipeline.set_prompt_template(get_prompt_template(prompt_style))

        st.markdown('<p class="sidebar-section">Knowledge Intake</p>', unsafe_allow_html=True)
        uploaded_files = st.file_uploader(
            "Upload documents",
            type=["pdf", "txt", "docx"],
            accept_multiple_files=True,
            help="You can select several files. Identical files are skipped within this session.",
        )
        if uploaded_files:
            for uploaded_file in uploaded_files:
                process_uploaded_document(uploaded_file)

        st.markdown('<p class="sidebar-section">Workspace</p>', unsafe_allow_html=True)
        key_ready = bool(os.getenv("GEMINI_API_KEY"))
        if not key_ready:
            try:
                key_ready = bool(st.secrets.get("GEMINI_API_KEY"))
            except Exception:
                key_ready = False
        if key_ready:
            st.caption("🔐 Gemini API key detected")
        else:
            st.warning("Add GEMINI_API_KEY in Streamlit Secrets to enable answers.")

        if st.session_state.messages:
            transcript = []
            for item in st.session_state.messages:
                speaker = "You" if item["role"] == "user" else "KnowLoom"
                transcript.append(f"## {speaker}\n\n{item['content']}")
            st.download_button(
                "Download conversation",
                data="\n\n---\n\n".join(transcript),
                file_name="knowloom_conversation.md",
                mime="text/markdown",
                use_container_width=True,
            )
            if st.button("Clear conversation", use_container_width=True):
                st.session_state.messages = []
                st.rerun()

        st.markdown('<p class="sidebar-section">Maintenance</p>', unsafe_allow_html=True)
        if st.button("Clear indexed documents", use_container_width=True):
            try:
                vector_store = VectorStore()
                vector_store.reset()
                st.session_state.rag_pipeline = RAGPipeline()
                st.session_state.processed_uploads = set()
                st.success("Document index cleared. Upload files to build a new workspace.")
            except Exception as error:
                st.error(f"Failed to reset knowledge base: {error}")

    return prompt_style


def render_header(prompt_style: str, chunk_count: int) -> None:
    assistant_turns = sum(1 for message in st.session_state.messages if message["role"] == "assistant")

    st.markdown(
        """
        <div class="hero-wrap">
            <span class="hero-kicker">KNOWLEDGE WORKSPACE</span>
            <h1 class="hero-title">Make every document easier to understand.</h1>
            <p class="hero-subtitle">
                Bring PDFs, reports, and notes together. Ask questions in plain language and inspect the source passages behind every answer.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f"""
            <div class="stats-card">
                <p class="stats-label">Indexed Chunks</p>
                <p class="stats-value">{chunk_count}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="stats-card" style="animation-delay:120ms;">
                <p class="stats-label">Generated Answers</p>
                <p class="stats-value">{assistant_turns}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f"""
            <div class="stats-card" style="animation-delay:240ms;">
                <p class="stats-label">Current Lens</p>
                <p class="stats-value" style="font-size:1.25rem;">{prompt_style}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_suggestions() -> None:
    st.markdown('<p class="suggestion-note">Start with a question like:</p>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("Summarize key financial highlights from uploaded reports", use_container_width=True):
            st.session_state.queued_prompt = "Summarize key financial highlights from uploaded reports"
    with c2:
        if st.button("List cybersecurity risks and recommendations from audit files", use_container_width=True):
            st.session_state.queued_prompt = "List cybersecurity risks and recommendations from audit files"
    with c3:
        if st.button("What policies mention remote work compliance requirements?", use_container_width=True):
            st.session_state.queued_prompt = "What policies mention remote work compliance requirements?"


def get_user_prompt() -> str:
    prompt = st.chat_input("Ask a question about your documents")
    if not prompt and st.session_state.queued_prompt:
        prompt = st.session_state.queued_prompt
        st.session_state.queued_prompt = ""
    return prompt


def main() -> None:
    init_session_state()
    inject_custom_css()
    prompt_style = render_sidebar()

    vector_store = VectorStore()
    chunk_count = get_document_count(vector_store)

    render_header(prompt_style, chunk_count)
    render_library(vector_store)
    st.write("")
    render_suggestions()
    st.divider()

    evidence_trail_number = 1
    for message in st.session_state.messages:
        avatar = "🧑" if message["role"] == "user" else "🪡"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            sources = message.get("sources", [])
            if sources:
                render_sources(sources, title=f"Sources used · Answer {evidence_trail_number}")
                evidence_trail_number += 1

    prompt = get_user_prompt()
    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🪡"):
        with st.spinner("Searching your documents and preparing an evidence-based answer..."):
            try:
                live_store = VectorStore()
                if not has_documents(live_store):
                    st.warning("No documents are indexed yet. Upload a file in the sidebar first.")
                    response = {
                        "answer": "I do not have indexed documents yet. Upload files in the sidebar to begin question answering.",
                        "sources": [],
                    }
                else:
                    response = st.session_state.rag_pipeline.query(prompt)
                    if not isinstance(response, dict):
                        response = {"answer": str(response), "sources": []}
            except Exception as error:
                response = {
                    "answer": "I hit an error while generating the answer. Please try again after checking your model and vector store configuration.",
                    "sources": [],
                }
                st.error(f"Query failed: {error}")

        st.markdown(response.get("answer", "No response generated."))
        render_sources(response.get("sources", []), title="Sources used for this answer")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response.get("answer", "No response generated."),
            "sources": response.get("sources", []),
        }
    )


if __name__ == "__main__":
    main()