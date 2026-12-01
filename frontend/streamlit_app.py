import html
import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="RAG Assistant · 3D Glass UI",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session State ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "indexed_docs" not in st.session_state:
    st.session_state.indexed_docs = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


def check_backend_health() -> bool:
    try:
        r = requests.get(f"{API}/health", timeout=2)
        return r.ok and r.json().get("status") == "ok"
    except Exception:
        return False


# ── 3D Glassmorphism & Animation Styles ───────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        --glass-bg: rgba(15, 23, 42, 0.52);
        --glass-bg-strong: rgba(15, 23, 42, 0.72);
        --glass-border: rgba(255, 255, 255, 0.14);
        --glass-highlight: rgba(255, 255, 255, 0.22);
        --accent-cyan: #22d3ee;
        --accent-indigo: #6366f1;
        --accent-violet: #a855f7;
        --text-primary: #f8fafc;
        --text-muted: #94a3b8;
    }

    /* Full-bleed animated 3D cosmic background */
    .stApp {
        background: radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.22), transparent 40%),
                    radial-gradient(circle at 85% 20%, rgba(34, 211, 238, 0.18), transparent 42%),
                    radial-gradient(circle at 50% 90%, rgba(168, 85, 247, 0.20), transparent 45%),
                    linear-gradient(135deg, #050816 0%, #0b1120 50%, #090d1f 100%);
        color: var(--text-primary);
        font-family: 'Inter', sans-serif;
        overflow-x: hidden;
    }

    /* Floating ambient 3D orbs */
    .bg-orb {
        position: fixed;
        border-radius: 50%;
        filter: blur(75px);
        opacity: 0.45;
        pointer-events: none;
        z-index: 0;
        animation: floatOrb 16s ease-in-out infinite alternate;
    }
    .orb-1 {
        width: 340px; height: 340px;
        background: radial-gradient(circle, #6366f1, transparent 70%);
        top: -80px; left: 18%;
    }
    .orb-2 {
        width: 300px; height: 300px;
        background: radial-gradient(circle, #22d3ee, transparent 70%);
        bottom: 6%; right: 8%;
        animation-delay: -5s;
        animation-duration: 20s;
    }
    .orb-3 {
        width: 240px; height: 240px;
        background: radial-gradient(circle, #a855f7, transparent 70%);
        top: 42%; right: 32%;
        animation-delay: -10s;
        animation-duration: 18s;
    }

    @keyframes floatOrb {
        0%   { transform: translate3d(0px, 0px, 0) scale(1); }
        50%  { transform: translate3d(28px, -24px, 0) scale(1.08); }
        100% { transform: translate3d(-22px, 26px, 0) scale(0.96); }
    }

    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(16px) scale(0.985); }
        to   { opacity: 1; transform: translateY(0) scale(1); }
    }

    @keyframes pulseDot {
        0%, 100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7); }
        50%      { box-shadow: 0 0 0 8px rgba(52, 211, 153, 0); }
    }

    @keyframes borderShimmer {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Hide default Streamlit chrome */
    #MainMenu, footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Glassmorphic Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(9, 14, 28, 0.65) !important;
        backdrop-filter: blur(22px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(22px) saturate(160%) !important;
        border-right: 1px solid var(--glass-border) !important;
        box-shadow: 12px 0 40px rgba(0, 0, 0, 0.35);
    }

    section[data-testid="stSidebar"] .stFileUploader > div > div {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 1px dashed rgba(34, 211, 238, 0.45) !important;
        border-radius: 16px !important;
        backdrop-filter: blur(12px);
        transition: all 0.25s ease;
    }
    section[data-testid="stSidebar"] .stFileUploader > div > div:hover {
        border-color: var(--accent-cyan) !important;
        box-shadow: 0 0 24px rgba(34, 211, 238, 0.22);
        transform: translateY(-2px);
    }

    /* 3D Hero Stage */
    .hero-wrap {
        perspective: 1100px;
        margin-bottom: 1.4rem;
        animation: fadeSlideUp 0.6s ease-out both;
    }
    .hero-card {
        position: relative;
        padding: 1.65rem 2rem;
        border-radius: 24px;
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.62), rgba(15, 23, 42, 0.48));
        backdrop-filter: blur(22px) saturate(180%);
        -webkit-backdrop-filter: blur(22px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.16);
        box-shadow:
            0 24px 60px rgba(0, 0, 0, 0.48),
            inset 0 1px 0 rgba(255, 255, 255, 0.22),
            0 0 40px rgba(99, 102, 241, 0.16);
        transform-style: preserve-3d;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease;
    }
    .hero-card:hover {
        transform: rotateX(2.5deg) rotateY(-2deg) translateY(-4px);
        box-shadow:
            0 32px 70px rgba(0, 0, 0, 0.55),
            inset 0 1px 0 rgba(255, 255, 255, 0.3),
            0 0 55px rgba(34, 211, 238, 0.22);
    }
    .hero-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.75rem;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(90deg, #f8fafc 0%, #67e8f9 45%, #a5b4fc 80%, #f0abfc 100%);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: borderShimmer 7s ease infinite;
    }
    .hero-subtitle {
        color: var(--text-muted);
        font-size: 0.95rem;
        margin: 0.4rem 0 1.15rem 0;
    }

    /* Status Pill */
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.38rem 0.9rem;
        border-radius: 999px;
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(255, 255, 255, 0.14);
        font-size: 0.8rem;
        font-weight: 500;
        color: #e2e8f0;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.14);
    }
    .dot-online {
        width: 9px; height: 9px; border-radius: 50%;
        background: #34d399;
        animation: pulseDot 2s infinite;
    }
    .dot-offline {
        width: 9px; height: 9px; border-radius: 50%;
        background: #f59e0b;
        box-shadow: 0 0 8px rgba(245, 158, 11, 0.7);
    }

    /* 3D Metric Cards Row */
    .metric-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.9rem;
    }
    .metric-card {
        padding: 0.85rem 1.1rem;
        border-radius: 16px;
        background: rgba(15, 23, 42, 0.48);
        border: 1px solid rgba(255, 255, 255, 0.12);
        box-shadow:
            0 10px 24px rgba(0, 0, 0, 0.28),
            inset 0 1px 0 rgba(255, 255, 255, 0.16);
        transition: transform 0.25s ease, border-color 0.25s ease;
    }
    .metric-card:hover {
        transform: translateY(-3px) scale(1.015);
        border-color: rgba(34, 211, 238, 0.45);
    }
    .metric-label {
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--text-muted);
    }
    .metric-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.4rem;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 0.15rem;
    }

    /* 3D Glassmorphic Buttons (with shimmer sweep & press depth) */
    .stButton > button {
        position: relative;
        overflow: hidden;
        width: 100%;
        border-radius: 14px !important;
        padding: 0.65rem 1.15rem !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 600 !important;
        letter-spacing: 0.02em;
        color: #f8fafc !important;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.72), rgba(34, 211, 238, 0.55)) !important;
        backdrop-filter: blur(14px) !important;
        border: 1px solid rgba(255, 255, 255, 0.26) !important;
        box-shadow:
            0 6px 0 rgba(30, 27, 75, 0.78),
            0 14px 28px rgba(99, 102, 241, 0.35),
            inset 0 1px 0 rgba(255, 255, 255, 0.42) !important;
        transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s ease, filter 0.2s ease !important;
    }
    .stButton > button::before {
        content: "";
        position: absolute;
        top: 0; left: -120%;
        width: 70%; height: 100%;
        background: linear-gradient(120deg, transparent, rgba(255, 255, 255, 0.38), transparent);
        transform: skewX(-22deg);
        transition: left 0.55s ease;
    }
    .stButton > button:hover:not(:disabled)::before {
        left: 145%;
    }
    .stButton > button:hover:not(:disabled) {
        transform: translateY(-3px) scale(1.015) !important;
        box-shadow:
            0 9px 0 rgba(30, 27, 75, 0.78),
            0 20px 36px rgba(34, 211, 238, 0.36),
            inset 0 1px 0 rgba(255, 255, 255, 0.55) !important;
        filter: brightness(1.08);
    }
    .stButton > button:active:not(:disabled) {
        transform: translateY(2px) scale(0.99) !important;
        box-shadow:
            0 2px 0 rgba(30, 27, 75, 0.85),
            0 6px 14px rgba(99, 102, 241, 0.28),
            inset 0 1px 0 rgba(255, 255, 255, 0.3) !important;
    }
    .stButton > button:disabled {
        opacity: 0.42 !important;
        box-shadow: 0 3px 0 rgba(15, 23, 42, 0.7) !important;
        cursor: not-allowed;
    }

    /* Chat Message Glass Cards */
    div[data-testid="stChatMessage"] {
        background: rgba(15, 23, 42, 0.54) !important;
        backdrop-filter: blur(18px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(18px) saturate(160%) !important;
        border: 1px solid rgba(255, 255, 255, 0.13) !important;
        border-radius: 20px !important;
        padding: 1rem 1.25rem !important;
        margin-bottom: 0.85rem !important;
        box-shadow:
            0 14px 36px rgba(0, 0, 0, 0.35),
            inset 0 1px 0 rgba(255, 255, 255, 0.14);
        animation: fadeSlideUp 0.35s ease-out both;
    }

    /* Source Evidence Glass Cards */
    .source-card {
        padding: 0.85rem 1rem;
        border-radius: 14px;
        margin-bottom: 0.65rem;
        background: rgba(15, 23, 42, 0.68);
        border: 1px solid rgba(34, 211, 238, 0.24);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.1);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .source-card:hover {
        transform: translateX(4px);
        border-color: rgba(34, 211, 238, 0.6);
    }
    .source-meta {
        display: flex;
        gap: 0.5rem;
        align-items: center;
        margin-bottom: 0.45rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
    }
    .badge-file {
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
        background: rgba(99, 102, 241, 0.28);
        border: 1px solid rgba(129, 140, 248, 0.45);
        color: #c7d2fe;
    }
    .badge-page {
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
        background: rgba(34, 211, 238, 0.2);
        border: 1px solid rgba(34, 211, 238, 0.45);
        color: #a5f3fc;
    }
    .source-preview {
        color: #cbd5e1;
        font-size: 0.85rem;
        line-height: 1.48;
    }

    /* Sidebar Indexed Document Pills */
    .doc-pill {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.55rem 0.8rem;
        margin-bottom: 0.5rem;
        border-radius: 12px;
        background: rgba(30, 41, 59, 0.58);
        border: 1px solid rgba(255, 255, 255, 0.12);
        font-size: 0.82rem;
        color: #e2e8f0;
    }
    .doc-chunks {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        padding: 0.15rem 0.45rem;
        border-radius: 999px;
        background: rgba(52, 211, 153, 0.2);
        color: #6ee7b7;
        border: 1px solid rgba(52, 211, 153, 0.4);
    }

    /* Frosted Chat Input Bar */
    div[data-testid="stChatInput"] {
        background: rgba(15, 23, 42, 0.72) !important;
        backdrop-filter: blur(18px) !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 18px !important;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.15);
    }

    /* Expander Glass */
    details[data-testid="stExpander"] {
        background: rgba(15, 23, 42, 0.45) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 14px !important;
    }
    </style>

    <div class="bg-orb orb-1"></div>
    <div class="bg-orb orb-2"></div>
    <div class="bg-orb orb-3"></div>
    """,
    unsafe_allow_html=True,
)


def render_sources(sources: list[dict]) -> None:
    if not sources:
        st.caption("No supporting document chunks were retrieved.")
        return
    for s in sources:
        src = html.escape(str(s.get("source", "unknown")))
        page = html.escape(str(s.get("page", "—")))
        preview = html.escape(str(s.get("preview", "")))
        st.markdown(
            f"""
            <div class="source-card">
                <div class="source-meta">
                    <span class="badge-file">📄 {src}</span>
                    <span class="badge-page">Page {page}</span>
                </div>
                <div class="source-preview">{preview}…</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ── Sidebar: Knowledge Base ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💎 Knowledge Base")
    st.caption("Upload PDFs to embed into ChromaDB.")

    uploaded = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    if st.button("⚡ Index PDF", disabled=uploaded is None):
        with st.spinner("Chunking & embedding PDF..."):
            try:
                r = requests.post(
                    f"{API}/ingest",
                    files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
                    timeout=120,
                )
                if r.ok:
                    chunks = r.json()["chunks_indexed"]
                    st.session_state.indexed_docs.append(
                        {"name": uploaded.name, "chunks": chunks}
                    )
                    st.success(f"Indexed {chunks} chunks from {uploaded.name}.")
                else:
                    st.error(r.text)
            except requests.RequestException as exc:
                st.error(f"Backend unreachable: {exc}")

    st.divider()
    st.markdown("#### 📚 Indexed This Session")
    if st.session_state.indexed_docs:
        for doc in st.session_state.indexed_docs:
            safe_name = html.escape(doc["name"])
            st.markdown(
                f"""
                <div class="doc-pill">
                    <span>{safe_name}</span>
                    <span class="doc-chunks">{doc['chunks']} chunks</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.caption("No PDFs indexed yet.")

    st.divider()
    if st.button("🧹 Clear Conversation"):
        st.session_state.messages = []
        st.rerun()


# ── Main 3D Glass Hero Card ───────────────────────────────────────────────────
is_online = check_backend_health()
status_dot = "dot-online" if is_online else "dot-offline"
status_text = "FastAPI Online" if is_online else "Backend Offline · Run uvicorn"
total_docs = len(st.session_state.indexed_docs)
total_chunks = sum(d["chunks"] for d in st.session_state.indexed_docs)
total_turns = sum(1 for m in st.session_state.messages if m["role"] == "user")

st.markdown(
    f"""
    <div class="hero-wrap">
        <div class="hero-card">
            <div class="hero-top">
                <h1 class="hero-title">Corrective RAG Assistant</h1>
                <div class="status-pill">
                    <span class="{status_dot}"></span>
                    <span>{status_text}</span>
                </div>
            </div>
            <p class="hero-subtitle">
                LangGraph Retrieve → Grade → Rewrite → Grounded Answer · Traced with LangSmith
            </p>
            <div class="metric-grid">
                <div class="metric-card">
                    <div class="metric-label">Session PDFs</div>
                    <div class="metric-value">{total_docs}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Indexed Chunks</div>
                    <div class="metric-value">{total_chunks}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Questions Asked</div>
                    <div class="metric-value">{total_turns}</div>
                </div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ── Quick-Start Glass Prompts (when chat is empty) ────────────────────────────
if not st.session_state.messages:
    st.markdown("##### ✨ Quick Prompts")
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("📄 Summarize key points"):
            st.session_state.pending_question = "Summarize the key points from the uploaded documents."
            st.rerun()
    with c2:
        if st.button("🔍 Find policy or rules"):
            st.session_state.pending_question = "What are the main policies, rules, or requirements mentioned?"
            st.rerun()
    with c3:
        if st.button("🧪 Test abstention"):
            st.session_state.pending_question = "What is the secret Mars colony launch date?"
            st.rerun()


# ── Chat History ──────────────────────────────────────────────────────────────
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant" and m.get("sources") is not None:
            with st.expander(f"Retrieved sources ({len(m['sources'])})"):
                render_sources(m["sources"])


# ── Handle New Question ───────────────────────────────────────────────────────
typed_question = st.chat_input("Ask anything about your uploaded PDFs...")
question = typed_question or st.session_state.pending_question
st.session_state.pending_question = None

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving, grading evidence, and generating..."):
            sources = []
            try:
                r = requests.post(
                    f"{API}/chat", json={"question": question}, timeout=120
                )
                if r.ok:
                    data = r.json()
                    answer = data["answer"]
                    sources = data.get("sources", [])
                    st.markdown(answer)
                    with st.expander(f"Retrieved sources ({len(sources)})"):
                        render_sources(sources)
                else:
                    answer = f"Request failed: {r.text}"
                    st.error(answer)
            except requests.RequestException as exc:
                answer = f"Could not reach FastAPI backend at `{API}`: {exc}"
                st.error(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )
