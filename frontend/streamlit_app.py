import html
import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="RAG Assistant",
    page_icon="🟠",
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


# ── Warm Stone & Molten Ember · 3D Glassmorphism Theme ───────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        --bg-stone: #E2E3DB;
        --bg-stone-soft: #EAEBE4;
        --ink-primary: #1D1A18;
        --ink-secondary: #5F5A54;
        --ember-core: #FF4A1C;
        --ember-warm: #FF784E;
        --ember-glow: rgba(255, 84, 36, 0.34);
        --glass-surface: rgba(255, 255, 255, 0.56);
        --glass-surface-strong: rgba(255, 255, 255, 0.74);
        --glass-border: rgba(255, 255, 255, 0.82);
        --glass-shadow: 0 18px 42px rgba(29, 26, 24, 0.08);
    }

    /* Warm editorial alabaster-stone canvas */
    .stApp {
        background:
            radial-gradient(circle at 50% 24%, rgba(255, 118, 72, 0.14), transparent 48%),
            radial-gradient(circle at 14% 84%, rgba(255, 255, 255, 0.55), transparent 44%),
            radial-gradient(circle at 88% 82%, rgba(212, 210, 198, 0.55), transparent 45%),
            linear-gradient(180deg, #E6E7DF 0%, #DFDFD7 55%, #D9DAD1 100%);
        color: var(--ink-primary);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Hide default Streamlit chrome */
    #MainMenu, footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Main container width for clean editorial balance */
    .block-container {
        max-width: 920px;
        padding-top: 1.4rem !important;
        padding-bottom: 5rem !important;
    }

    /* ── Frosted Light Glass Sidebar ─────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: rgba(242, 242, 236, 0.72) !important;
        backdrop-filter: blur(24px) saturate(150%) !important;
        -webkit-backdrop-filter: blur(24px) saturate(150%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.85) !important;
        box-shadow: 10px 0 32px rgba(29, 26, 24, 0.06);
    }
    section[data-testid="stSidebar"] * {
        color: var(--ink-primary);
    }
    section[data-testid="stSidebar"] .stFileUploader > div > div {
        background: rgba(255, 255, 255, 0.62) !important;
        border: 1.5px dashed rgba(255, 74, 28, 0.42) !important;
        border-radius: 18px !important;
        transition: all 0.25s ease;
    }
    section[data-testid="stSidebar"] .stFileUploader > div > div:hover {
        border-color: var(--ember-core) !important;
        background: rgba(255, 255, 255, 0.85) !important;
        box-shadow: 0 10px 24px rgba(255, 74, 28, 0.12);
        transform: translateY(-2px);
    }

    /* ── Top Minimal Status Bar ──────────────────────────────────────────── */
    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.55rem 1rem;
        margin-bottom: 1.2rem;
        border-radius: 999px;
        background: var(--glass-surface);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        border: 1px solid var(--glass-border);
        box-shadow: 0 8px 24px rgba(29, 26, 24, 0.05), inset 0 1px 0 rgba(255,255,255,0.9);
    }
    .brand-tag {
        display: inline-flex;
        align-items: center;
        gap: 0.55rem;
        font-weight: 700;
        font-size: 0.92rem;
        letter-spacing: -0.01em;
        color: var(--ink-primary);
    }
    .brand-dot {
        width: 10px; height: 10px; border-radius: 50%;
        background: radial-gradient(circle at 35% 35%, #FF8A65, #FF3D00);
        box-shadow: 0 0 10px rgba(255, 61, 0, 0.55);
    }
    .topbar-right {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-size: 0.78rem;
        color: var(--ink-secondary);
        font-weight: 500;
    }
    .status-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.25rem 0.72rem;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.72);
        border: 1px solid rgba(29, 26, 24, 0.08);
        color: var(--ink-primary);
    }
    .dot-live {
        width: 8px; height: 8px; border-radius: 50%;
        background: #10B981;
        animation: livePulse 2.2s infinite;
    }
    .dot-off {
        width: 8px; height: 8px; border-radius: 50%;
        background: #F59E0B;
    }

    @keyframes livePulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.55); }
        50%      { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
    }

    /* ── Centerpiece 3D Animated Living Ember Orb (New Chat Hero) ────────── */
    .orb-stage {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 2.2rem 1rem 1.8rem 1rem;
        text-align: center;
        perspective: 1000px;
        animation: stageEnter 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    @keyframes stageEnter {
        from { opacity: 0; transform: translateY(18px) scale(0.96); }
        to   { opacity: 1; transform: translateY(0) scale(1); }
    }

    .orb-shell {
        position: relative;
        width: 210px;
        height: 210px;
        border-radius: 50%;
        padding: 13px;
        background: radial-gradient(circle at 35% 25%, #FFB199 0%, #FF6A45 48%, #FF3D00 100%);
        box-shadow:
            0 24px 55px rgba(255, 74, 28, 0.28),
            0 12px 26px rgba(29, 26, 24, 0.16),
            inset 0 2px 10px rgba(255, 255, 255, 0.65),
            inset 0 -6px 16px rgba(196, 38, 0, 0.45);
        animation: orbFloat 5.6s ease-in-out infinite, orbHalo 4.2s ease-in-out infinite alternate;
        transform-style: preserve-3d;
        transition: transform 0.35s ease;
    }
    .orb-shell:hover {
        transform: scale(1.045) rotateX(6deg) rotateY(-6deg);
    }

    .orb-core {
        position: relative;
        width: 100%;
        height: 100%;
        border-radius: 50%;
        overflow: hidden;
        background: radial-gradient(circle at 50% 68%, #47393B 0%, #2C2224 55%, #1A1416 100%);
        box-shadow:
            inset 0 10px 24px rgba(0, 0, 0, 0.42),
            inset 0 -10px 22px rgba(255, 92, 42, 0.22);
    }

    /* Animated molten-orange liquid aurora upper hemisphere */
    .orb-ember-layer {
        position: absolute;
        top: -22%;
        left: -25%;
        width: 150%;
        height: 82%;
        background:
            radial-gradient(ellipse at 52% 88%, #FF8A3D 0%, #FF4500 42%, #D92600 80%, #9E1400 100%);
        border-radius: 42% 58% 48% 52% / 54% 46% 58% 42%;
        filter: blur(5px);
        animation: emberWave 6.5s ease-in-out infinite alternate;
    }

    /* Secondary flowing ember highlight for 3D depth */
    .orb-ember-glow {
        position: absolute;
        top: 6%;
        left: -15%;
        width: 130%;
        height: 60%;
        background: radial-gradient(ellipse at 50% 78%, rgba(255, 165, 92, 0.85) 0%, rgba(255, 72, 20, 0.65) 48%, transparent 78%);
        border-radius: 55% 45% 52% 48% / 44% 56% 44% 56%;
        filter: blur(8px);
        animation: emberDrift 8.2s ease-in-out infinite alternate-reverse;
    }

    /* Soft center horizon mist & dark fluid crest */
    .orb-dark-crest {
        position: absolute;
        bottom: -26%;
        left: -20%;
        width: 140%;
        height: 74%;
        background: radial-gradient(ellipse at 50% 18%, rgba(92, 78, 82, 0.55) 0%, rgba(44, 34, 37, 0.94) 38%, #1C1517 85%);
        border-radius: 48% 52% 44% 56% / 36% 42% 58% 64%;
        filter: blur(4px);
        animation: darkWave 7.4s ease-in-out infinite alternate;
    }

    /* 3D specular glass sheen */
    .orb-glass-sheen {
        position: absolute;
        inset: 0;
        border-radius: 50%;
        background:
            radial-gradient(circle at 32% 20%, rgba(255, 255, 255, 0.36) 0%, rgba(255, 255, 255, 0.08) 26%, transparent 52%),
            radial-gradient(circle at 50% 54%, rgba(255, 255, 255, 0.24) 0%, transparent 16%);
        pointer-events: none;
    }

    /* Floating floor shadow beneath the 3D orb */
    .orb-shadow {
        width: 145px;
        height: 22px;
        margin-top: 1.1rem;
        border-radius: 50%;
        background: radial-gradient(ellipse at center, rgba(29, 26, 24, 0.22) 0%, rgba(255, 74, 28, 0.1) 45%, transparent 75%);
        filter: blur(5px);
        animation: shadowBreathe 5.6s ease-in-out infinite;
    }

    @keyframes orbFloat {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50%      { transform: translateY(-10px) rotate(1.5deg); }
    }
    @keyframes shadowBreathe {
        0%, 100% { transform: scale(1); opacity: 0.9; }
        50%      { transform: scale(0.84); opacity: 0.55; }
    }
    @keyframes orbHalo {
        0%   { box-shadow: 0 22px 50px rgba(255, 74, 28, 0.24), 0 10px 24px rgba(29, 26, 24, 0.14), inset 0 2px 10px rgba(255, 255, 255, 0.65); }
        100% { box-shadow: 0 28px 68px rgba(255, 74, 28, 0.38), 0 14px 30px rgba(29, 26, 24, 0.16), inset 0 2px 14px rgba(255, 255, 255, 0.78); }
    }
    @keyframes emberWave {
        0%   { transform: translateY(0px) rotate(-4deg) scale(1); border-radius: 42% 58% 48% 52% / 54% 46% 58% 42%; }
        50%  { transform: translateY(8px) rotate(5deg) scale(1.05); border-radius: 54% 46% 58% 42% / 44% 56% 48% 52%; }
        100% { transform: translateY(-4px) rotate(-2deg) scale(0.98); border-radius: 46% 54% 42% 58% / 58% 42% 54% 46%; }
    }
    @keyframes emberDrift {
        0%   { transform: translateX(-8px) translateY(2px) scale(1); }
        50%  { transform: translateX(10px) translateY(9px) scale(1.08); }
        100% { transform: translateX(-4px) translateY(-3px) scale(0.96); }
    }
    @keyframes darkWave {
        0%   { transform: translateY(0px) rotate(3deg) scale(1); }
        50%  { transform: translateY(-7px) rotate(-4deg) scale(1.04); }
        100% { transform: translateY(4px) rotate(2deg) scale(0.99); }
    }

    .orb-status {
        margin-top: 0.9rem;
        font-size: 1.55rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ink-primary);
    }
    .orb-caption {
        margin-top: 0.35rem;
        font-size: 0.95rem;
        color: var(--ink-secondary);
        max-width: 460px;
    }

    /* ── 3D Frosted Glass & Ember Buttons ────────────────────────────────── */
    .stButton > button {
        position: relative;
        overflow: hidden;
        width: 100%;
        border-radius: 16px !important;
        padding: 0.68rem 1.1rem !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        color: var(--ink-primary) !important;
        background: var(--glass-surface-strong) !important;
        backdrop-filter: blur(16px) !important;
        border: 1px solid rgba(255, 255, 255, 0.9) !important;
        box-shadow:
            0 4px 0 rgba(186, 184, 174, 0.72),
            0 12px 24px rgba(29, 26, 24, 0.08),
            inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
        transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s ease, background 0.2s ease !important;
    }
    .stButton > button:hover:not(:disabled) {
        transform: translateY(-3px) !important;
        background: rgba(255, 255, 255, 0.92) !important;
        border-color: rgba(255, 74, 28, 0.45) !important;
        box-shadow:
            0 7px 0 rgba(255, 74, 28, 0.24),
            0 18px 30px rgba(255, 74, 28, 0.14),
            inset 0 1px 0 rgba(255, 255, 255, 1) !important;
    }
    .stButton > button:active:not(:disabled) {
        transform: translateY(2px) !important;
        box-shadow:
            0 1px 0 rgba(186, 184, 174, 0.8),
            0 5px 12px rgba(29, 26, 24, 0.08) !important;
    }

    /* Primary Ember 3D Button in Sidebar */
    section[data-testid="stSidebar"] button[kind="primary"] {
        color: #FFFFFF !important;
        background: linear-gradient(135deg, #FF5526 0%, #FF784E 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.35) !important;
        box-shadow:
            0 5px 0 #C4320A,
            0 14px 26px rgba(255, 74, 28, 0.32),
            inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"]:hover:not(:disabled) {
        background: linear-gradient(135deg, #FF4716 0%, #FF6B3D 100%) !important;
        box-shadow:
            0 7px 0 #C4320A,
            0 20px 34px rgba(255, 74, 28, 0.42),
            inset 0 1px 0 rgba(255, 255, 255, 0.55) !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"]:active:not(:disabled) {
        box-shadow: 0 2px 0 #C4320A, 0 8px 14px rgba(255, 74, 28, 0.25) !important;
    }

    /* ── Chat Message Frosted Glass Cards ────────────────────────────────── */
    div[data-testid="stChatMessage"] {
        background: var(--glass-surface-strong) !important;
        backdrop-filter: blur(20px) saturate(150%) !important;
        -webkit-backdrop-filter: blur(20px) saturate(150%) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 22px !important;
        padding: 1.05rem 1.3rem !important;
        margin-bottom: 0.9rem !important;
        color: var(--ink-primary) !important;
        box-shadow: var(--glass-shadow), inset 0 1px 0 rgba(255, 255, 255, 0.9);
        animation: stageEnter 0.35s ease-out both;
    }
    div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] li {
        color: var(--ink-primary) !important;
    }

    /* Source Evidence Glass Cards */
    .source-card {
        padding: 0.85rem 1rem;
        border-radius: 15px;
        margin-bottom: 0.6rem;
        background: rgba(255, 255, 255, 0.72);
        border: 1px solid rgba(255, 74, 28, 0.2);
        box-shadow: 0 6px 16px rgba(29, 26, 24, 0.05);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .source-card:hover {
        transform: translateX(4px);
        border-color: var(--ember-core);
    }
    .source-meta {
        display: flex;
        gap: 0.45rem;
        align-items: center;
        margin-bottom: 0.45rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
    }
    .badge-file {
        padding: 0.16rem 0.55rem;
        border-radius: 999px;
        background: rgba(255, 74, 28, 0.12);
        border: 1px solid rgba(255, 74, 28, 0.28);
        color: #C2330C;
    }
    .badge-page {
        padding: 0.16rem 0.55rem;
        border-radius: 999px;
        background: rgba(29, 26, 24, 0.07);
        border: 1px solid rgba(29, 26, 24, 0.12);
        color: var(--ink-primary);
    }
    .source-preview {
        color: var(--ink-secondary);
        font-size: 0.84rem;
        line-height: 1.5;
    }

    /* Sidebar Indexed Document Pills */
    .doc-pill {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.55rem 0.8rem;
        margin-bottom: 0.45rem;
        border-radius: 13px;
        background: rgba(255, 255, 255, 0.72);
        border: 1px solid rgba(255, 255, 255, 0.95);
        box-shadow: 0 4px 12px rgba(29, 26, 24, 0.05);
        font-size: 0.82rem;
        color: var(--ink-primary);
    }
    .doc-chunks {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        padding: 0.14rem 0.48rem;
        border-radius: 999px;
        background: rgba(255, 74, 28, 0.12);
        color: #C2330C;
        font-weight: 500;
    }

    /* Frosted Chat Input Bar */
    div[data-testid="stChatInput"] {
        background: rgba(255, 255, 255, 0.78) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(255, 255, 255, 0.95) !important;
        border-radius: 20px !important;
        box-shadow: 0 14px 34px rgba(29, 26, 24, 0.10), inset 0 1px 0 rgba(255, 255, 255, 1);
    }
    div[data-testid="stChatInput"] textarea {
        color: var(--ink-primary) !important;
    }

    details[data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.5) !important;
        border: 1px solid rgba(29, 26, 24, 0.08) !important;
        border-radius: 14px !important;
    }
    </style>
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
    st.markdown("### 🟠 Knowledge Base")
    st.caption("Upload PDFs to embed into ChromaDB.")

    uploaded = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    if st.button("⚡ Index PDF", type="primary", disabled=uploaded is None):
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
    st.markdown("#### Indexed This Session")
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
    if st.button("✨ New Chat"):
        st.session_state.messages = []
        st.rerun()


# ── Minimal Frosted Topbar ────────────────────────────────────────────────────
is_online = check_backend_health()
dot_cls = "dot-live" if is_online else "dot-off"
status_label = "API Online" if is_online else "API Offline"
total_docs = len(st.session_state.indexed_docs)
total_chunks = sum(d["chunks"] for d in st.session_state.indexed_docs)

st.markdown(
    f"""
    <div class="topbar">
        <div class="brand-tag">
            <span class="brand-dot"></span>
            <span>Corrective RAG Assistant</span>
        </div>
        <div class="topbar-right">
            <span>{total_docs} PDFs · {total_chunks} chunks</span>
            <span class="status-chip">
                <span class="{dot_cls}"></span>
                <span>{status_label}</span>
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ── Centerpiece 3D Animated Orb (Every New Chat) ──────────────────────────────
if not st.session_state.messages:
    st.markdown(
        """
        <div class="orb-stage">
            <div class="orb-shell">
                <div class="orb-core">
                    <div class="orb-ember-layer"></div>
                    <div class="orb-ember-glow"></div>
                    <div class="orb-dark-crest"></div>
                    <div class="orb-glass-sheen"></div>
                </div>
            </div>
            <div class="orb-shadow"></div>
            <div class="orb-status">Listening…</div>
            <div class="orb-caption">
                Upload a PDF in the sidebar and ask anything — answers are strictly grounded in your documents.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("📄 Summarize key points"):
            st.session_state.pending_question = "Summarize the key points from the uploaded documents."
            st.rerun()
    with c2:
        if st.button("🔍 Find policies & rules"):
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
typed_question = st.chat_input("Ask about your uploaded documents…")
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
