import requests
import streamlit as st
import uuid


API_BASE_URL = "http://127.0.0.1:8000"

CUSTOM_CSS = """
<style>
/* ── Base ─────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0f1117;
    color: #e2e8f0;
}

/* ── Main container ───────────────────────────────────────── */
.block-container {
    padding: 2rem 2.5rem 3rem !important;
    max-width: 1300px;
}

/* ── Sidebar ──────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: #161b27 !important;
    border-right: 1px solid #1e293b;
}

[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #94a3b8 !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f1f5f9 !important;
}

/* ── Page header ──────────────────────────────────────────── */
.page-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.25rem;
}

.page-title {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.2;
}

.page-subtitle {
    font-size: 0.9rem;
    color: #64748b;
    margin: 0.25rem 0 0 0;
}

/* ── Metric cards ─────────────────────────────────────────── */
[data-testid="metric-container"] {
    background: #1e2433 !important;
    border: 1px solid #2d3748 !important;
    border-radius: 12px !important;
    padding: 1rem 1.25rem !important;
}

[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #a78bfa !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
}

[data-testid="metric-container"] [data-testid="stMetricLabel"] {
    color: #64748b !important;
    font-size: 0.75rem !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* ── Buttons ──────────────────────────────────────────────── */
.stButton > button {
    border-radius: 8px !important;
    font-size: 0.875rem !important;
    font-weight: 500 !important;
    padding: 0.4rem 1rem !important;
    transition: all 0.2s ease !important;
    border: none !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #fff !important;
    box-shadow: 0 2px 8px rgba(99,102,241,0.35) !important;
}

.stButton > button[kind="primary"]:hover {
    box-shadow: 0 4px 16px rgba(99,102,241,0.5) !important;
    transform: translateY(-1px) !important;
}

.stButton > button[kind="secondary"] {
    background: #1e2433 !important;
    color: #94a3b8 !important;
    border: 1px solid #2d3748 !important;
}

.stButton > button[kind="secondary"]:hover {
    background: #263045 !important;
    color: #e2e8f0 !important;
    border-color: #4b5563 !important;
}

/* ── Delete buttons ───────────────────────────────────────── */
.stButton > button[kind="tertiary"] {
    background: transparent !important;
    color: #f87171 !important;
    border: 1px solid #3f1f1f !important;
    font-size: 0.8rem !important;
}

.stButton > button[kind="tertiary"]:hover {
    background: #3f1f1f !important;
}

/* ── File uploader ────────────────────────────────────────── */
[data-testid="stFileUploader"] {
    background: #1e2433 !important;
    border: 1.5px dashed #2d3748 !important;
    border-radius: 10px !important;
    padding: 0.5rem !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: #6366f1 !important;
}

/* ── Checkboxes ───────────────────────────────────────────── */
[data-testid="stCheckbox"] label {
    font-size: 0.85rem !important;
    color: #94a3b8 !important;
}

/* ── Expanders ────────────────────────────────────────────── */
[data-testid="stExpander"] {
    background: #1e2433 !important;
    border: 1px solid #2d3748 !important;
    border-radius: 10px !important;
    margin-bottom: 0.5rem !important;
}

[data-testid="stExpander"] summary {
    font-size: 0.875rem !important;
    font-weight: 500 !important;
    color: #cbd5e1 !important;
}

/* ── Chat area ────────────────────────────────────────────── */
.section-label {
    font-size: 0.7rem;
    font-weight: 600;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.75rem;
}

[data-testid="stChatMessage"] {
    background: #1a2130 !important;
    border: 1px solid #1e2d40 !important;
    border-radius: 12px !important;
    padding: 0.75rem 1rem !important;
    margin-bottom: 0.5rem !important;
}

[data-testid="stChatMessage"][data-testid*="user"] {
    background: #1a1f35 !important;
    border-color: #2a3060 !important;
}

[data-testid="stChatInput"] textarea {
    background: #1e2433 !important;
    border: 1.5px solid #2d3748 !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-size: 0.9rem !important;
}

[data-testid="stChatInput"] textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
}

/* ── Source cards ─────────────────────────────────────────── */
.source-card {
    background: #1a2130;
    border: 1px solid #1e2d40;
    border-radius: 10px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.6rem;
    font-size: 0.8rem;
}

.source-card .filename {
    font-weight: 600;
    color: #818cf8;
    margin-bottom: 0.25rem;
}

.source-card .meta {
    color: #475569;
    font-size: 0.72rem;
    margin-bottom: 0.35rem;
}

.source-card .preview {
    color: #94a3b8;
    line-height: 1.5;
    border-left: 2px solid #2d3748;
    padding-left: 0.6rem;
    margin-top: 0.4rem;
}

/* ── Divider ──────────────────────────────────────────────── */
hr {
    border-color: #1e293b !important;
    margin: 1.25rem 0 !important;
}

/* ── Info / success / error boxes ────────────────────────── */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-size: 0.875rem !important;
}

/* ── Spinner text ─────────────────────────────────────────── */
.stSpinner > div {
    border-top-color: #6366f1 !important;
}

/* ── Sticky chat input backdrop ──────────────────────────────── */
[data-testid="stBottom"] {
    background: linear-gradient(to top, #0f1117 75%, transparent) !important;
    padding-top: 1.25rem !important;
    padding-bottom: 0.5rem !important;
}

/* ── Scrollbar ────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0f1117; }
::-webkit-scrollbar-thumb { background: #2d3748; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #4b5563; }
</style>
"""


def list_documents() -> list[dict]:
    response = requests.get(f"{API_BASE_URL}/documents", timeout=30)
    response.raise_for_status()
    return response.json().get("documents", [])


def upload_document(uploaded_file) -> dict:
    files = {
        "file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type or "application/octet-stream")
    }
    response = requests.post(f"{API_BASE_URL}/documents/upload", files=files, timeout=120)
    response.raise_for_status()
    return response.json()


def delete_document(document_id: str, delete_token: str) -> dict:
    response = requests.delete(
        f"{API_BASE_URL}/documents/{document_id}",
        headers={"X-Delete-Token": delete_token},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def get_or_create_session_id() -> str:
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    return st.session_state.session_id


def load_remote_chat_history(session_id: str) -> list[dict]:
    response = requests.get(f"{API_BASE_URL}/chat/history/{session_id}", timeout=30)
    response.raise_for_status()
    return response.json().get("messages", [])


def delete_remote_chat_history(session_id: str) -> None:
    response = requests.delete(f"{API_BASE_URL}/chat/history/{session_id}", timeout=30)
    response.raise_for_status()


def chat_with_documents(
    query: str,
    document_ids: list[str] | None = None,
    history: list[dict] | None = None,
    session_id: str | None = None,
    top_k: int = 4,
) -> dict:
    payload = {
        "query": query,
        "document_ids": document_ids or [],
        "history": history or [],
        "session_id": session_id,
        "top_k": top_k,
    }
    response = requests.post(f"{API_BASE_URL}/chat", json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def get_question_suggestions(document_id: str | None = None, count: int = 5) -> dict:
    payload = {"document_id": document_id, "count": count}
    response = requests.post(f"{API_BASE_URL}/chat/suggestions", json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def build_chat_history(max_turns: int = 4) -> list[dict]:
    history = st.session_state.get("messages", [])
    if not history:
        return []
    return history[-max_turns * 2 :]


def extract_error_message(exc: requests.RequestException) -> str:
    response = exc.response
    if response is None:
        return str(exc)
    try:
        payload = response.json()
    except ValueError:
        return response.text or str(exc)
    detail = payload.get("detail")
    if isinstance(detail, str):
        return detail
    return str(payload)


def render_sidebar(documents: list[dict]) -> list[str]:
    st.sidebar.markdown(
        "<div style='padding:0.5rem 0 0.25rem'>"
        "<span style='font-size:1.3rem;font-weight:700;color:#f1f5f9'>📄 DocChat</span><br>"
        "<span style='font-size:0.78rem;color:#475569'>AI-powered document Q&A</span>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.sidebar.divider()

    st.sidebar.markdown("<p style='font-size:0.75rem;font-weight:600;color:#6366f1;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.4rem'>Upload</p>", unsafe_allow_html=True)
    uploaded_file = st.sidebar.file_uploader(
        "Drop or browse a file",
        type=["pdf", "docx", "txt", "md", "csv"],
        accept_multiple_files=False,
        help="Supported: PDF, DOCX, TXT, MD, CSV",
        label_visibility="collapsed",
    )

    if uploaded_file:
        st.sidebar.markdown(f"<p style='font-size:0.8rem;color:#94a3b8;margin:0.25rem 0'>📎 {uploaded_file.name}</p>", unsafe_allow_html=True)
        if st.sidebar.button("Upload & Index", type="primary", use_container_width=True):
            with st.spinner("Indexing..."):
                try:
                    result = upload_document(uploaded_file)
                    st.sidebar.success(result.get("message", "Upload complete."))
                    st.rerun()
                except requests.RequestException as exc:
                    st.sidebar.error(extract_error_message(exc))

    st.sidebar.divider()

    selected_ids: list[str] = []
    if documents:
        st.sidebar.markdown("<p style='font-size:0.75rem;font-weight:600;color:#6366f1;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.5rem'>Library</p>", unsafe_allow_html=True)

        col1, col2 = st.sidebar.columns(2)
        col1.metric("Docs", len(documents))
        col2.metric("Chunks", sum(doc.get("chunk_count", 0) for doc in documents))

        with st.sidebar.expander("Choose sources", expanded=True):
            for document in documents:
                label = f"{document['filename']}  ·  {document['chunk_count']} chunks"
                if st.checkbox(label, value=True, key=f"select_{document['id']}"):
                    selected_ids.append(document["id"])

        with st.sidebar.expander("Manage documents", expanded=False):
            delete_token = st.text_input(
                "Delete password",
                type="password",
                key="delete_documents_token",
                help="Required before deleting indexed documents.",
            )
            for document in documents:
                col_a, col_b = st.columns([3, 1])
                col_a.markdown(f"<span style='font-size:0.8rem;color:#94a3b8'>{document['filename']}</span>", unsafe_allow_html=True)
                if col_b.button(
                    "✕",
                    key=f"delete_{document['id']}",
                    help=f"Delete {document['filename']}",
                    disabled=not delete_token,
                ):
                    try:
                        delete_document(document["id"], delete_token)
                        st.sidebar.success(f"Deleted {document['filename']}")
                        st.rerun()
                    except requests.RequestException as exc:
                        st.sidebar.error(extract_error_message(exc))
    else:
        st.sidebar.info("No documents yet. Upload one above to get started.")

    return selected_ids


def render_sources(sources: list[dict]) -> None:
    if not sources:
        st.markdown(
            "<div style='text-align:center;padding:2rem 1rem;color:#334155;font-size:0.85rem'>"
            "<div style='font-size:1.5rem;margin-bottom:0.5rem'>🔍</div>"
            "Source snippets will appear here after you ask a question."
            "</div>",
            unsafe_allow_html=True,
        )
        return

    for source in sources:
        score_pct = f"{source['score']:.0%}" if isinstance(source['score'], float) else source['score']
        st.markdown(
            f"""<div class="source-card">
                <div class="filename">📄 {source['filename']}</div>
                <div class="meta">Score: {score_pct} &nbsp;·&nbsp; Chunk #{source.get('chunk_index', '–')}</div>
                <div class="preview">{source.get('text_preview', '')}</div>
            </div>""",
            unsafe_allow_html=True,
        )


def clear_chat_history() -> None:
    st.session_state.messages = []
    st.session_state.last_sources = []


def get_latest_document(documents: list[dict]) -> dict | None:
    if not documents:
        return None
    return max(documents, key=lambda document: document.get("uploaded_at", ""))


def render_question_suggestions(documents: list[dict]) -> None:
    latest_document = get_latest_document(documents)
    if latest_document is None:
        return

    latest_document_id = latest_document["id"]
    cache_key = "suggested_questions"
    cached = st.session_state.get(cache_key)

    if not cached or cached.get("document_id") != latest_document_id:
        try:
            result = get_question_suggestions(document_id=latest_document_id, count=5)
            st.session_state[cache_key] = {
                "document_id": latest_document_id,
                "filename": latest_document["filename"],
                "questions": result.get("questions", []),
            }
        except requests.RequestException:
            st.session_state[cache_key] = {
                "document_id": latest_document_id,
                "filename": latest_document["filename"],
                "questions": [],
            }

    suggestions = st.session_state.get(cache_key, {}).get("questions", [])
    if not suggestions:
        return

    st.caption(f"Suggested from latest upload: {latest_document['filename']}")
    columns = st.columns(2)
    for index, question in enumerate(suggestions):
        column = columns[index % 2]
        if column.button(question, key=f"suggestion_{latest_document_id}_{index}", use_container_width=True):
            st.session_state.pending_query = question
            st.rerun()


def submit_chat_query(query: str, selected_document_ids: list[str], msg_container) -> None:
    history = build_chat_history(max_turns=4)
    st.session_state.messages.append({"role": "user", "content": query})

    with msg_container:
        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Searching your documents..."):
                try:
                    result = chat_with_documents(
                        query,
                        selected_document_ids,
                        history=history,
                        session_id=st.session_state.session_id,
                    )
                    answer = result.get("answer", "No answer returned.")
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    st.session_state.last_sources = result.get("sources", [])
                except requests.RequestException as exc:
                    error_message = extract_error_message(exc)
                    st.error(error_message)
                    st.session_state.messages.append({"role": "assistant", "content": error_message})
                    st.session_state.last_sources = []


def main() -> None:
    st.set_page_config(page_title="DocChat", page_icon="📄", layout="wide")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "last_sources" not in st.session_state:
        st.session_state.last_sources = []

    if not st.session_state.messages:
        try:
            stored_messages = load_remote_chat_history(st.session_state.session_id)
            if stored_messages:
                st.session_state.messages = stored_messages
        except requests.RequestException:
            pass

    # ── Header ────────────────────────────────────────────────
    head_col1, head_col2 = st.columns([5, 1])
    with head_col1:
        st.markdown(
            "<h1 class='page-title'>AI Document Chat</h1>"
            "<p class='page-subtitle'>Upload documents, ask questions, get grounded answers from your files.</p>",
            unsafe_allow_html=True,
        )
        if "session_id" in st.session_state:
            st.markdown("**Session ID:**")
            st.code(st.session_state.session_id, language=None)
    with head_col2:
        st.markdown("<div style='height:1.4rem'></div>", unsafe_allow_html=True)
        if st.button("Clear chat", type="secondary", use_container_width=True):
            if "session_id" in st.session_state:
                try:
                    delete_remote_chat_history(st.session_state.session_id)
                except requests.RequestException:
                    pass
            clear_chat_history()
            st.rerun()

    try:
        documents = list_documents()
    except requests.RequestException as exc:
        st.error(
            f"Cannot reach the backend at `{API_BASE_URL}`. Make sure FastAPI is running.\n\n"
            f"Details: {extract_error_message(exc)}"
        )
        return

    selected_document_ids = render_sidebar(documents)

    # ── Stats row ──────────────────────────────────────────────
    mc1, mc2, mc3, _ = st.columns([1, 1, 1, 3])
    mc1.metric("Indexed docs", len(documents))
    mc2.metric("Active sources", len(selected_document_ids))
    mc3.metric("Total chunks", sum(doc.get("chunk_count", 0) for doc in documents))

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    st.divider()

    # ── Chat + Sources ─────────────────────────────────────────
    chat_col, src_col = st.columns([3, 1], gap="large")

    with chat_col:
        st.markdown("<p class='section-label'>Conversation</p>", unsafe_allow_html=True)

        scope_text = (
            f"Searching across **{len(selected_document_ids)}** selected document(s)."
            if selected_document_ids
            else "No filter — searching **all** indexed documents."
        )
        st.caption(scope_text)

        # Container is defined first so new messages are injected above the input
        msg_container = st.container()
        with msg_container:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

        render_question_suggestions(documents)

        pending_query = st.session_state.pop("pending_query", None)
        if pending_query:
            submit_chat_query(pending_query, selected_document_ids, msg_container)

        query = st.chat_input("Ask something about your documents…")
        if query:
            submit_chat_query(query, selected_document_ids, msg_container)

    with src_col:
        st.markdown("<p class='section-label'>Sources</p>", unsafe_allow_html=True)
        render_sources(st.session_state.last_sources)


if __name__ == "__main__":
    main()
