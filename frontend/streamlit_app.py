import html
from datetime import datetime
from uuid import uuid4
import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Ember RAG · AI Document Chat",
    page_icon="🟠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Multi-Chat Session State ──────────────────────────────────────────────────
if "chats" not in st.session_state:
    first_id = uuid4().hex[:8]
    st.session_state.chats = {
        first_id: {"title": "New Chat", "messages": []}
    }
    st.session_state.active_chat_id = first_id
if "indexed_docs" not in st.session_state:
    st.session_state.indexed_docs = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


def active_chat() -> dict:
    return st.session_state.chats[st.session_state.active_chat_id]


def create_new_chat() -> None:
    new_id = uuid4().hex[:8]
    st.session_state.chats[new_id] = {"title": "New Chat", "messages": []}
    st.session_state.active_chat_id = new_id


def check_backend_health() -> bool:
    try:
        r = requests.get(f"{API}/health", timeout=2)
        return r.ok and r.json().get("status") == "ok"
    except Exception:
        return False


is_empty_chat = len(active_chat()["messages"]) == 0

# ── Warm Stone & Molten Ember · Flagship Chatbot Theme ────────────────────────
empty_lock_css = (
    """
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        overflow: hidden !important;
        height: 100vh !important;
    }
    .block-container {
        padding-top: 0.5rem !important;
        padding-bottom: 1rem !important;
    }
    """
    if is_empty_chat
    else """
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 6.5rem !important;
    }
    """
)

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {{
        --bg-stone: #E4E5DD;
        --ink-primary: #1D1A18;
        --ink-secondary: #6A645D;
        --ember-core: #FF4A1C;
        --ember-warm: #FF784E;
        --glass-surface: rgba(255, 255, 255, 0.68);
        --glass-strong: rgba(255, 255, 255, 0.86);
        --soft-line: rgba(29, 26, 24, 0.08);
    }}

    .stApp, [data-testid="stAppViewContainer"] {{
        background:
            radial-gradient(circle at 52% 28%, rgba(255, 112, 67, 0.14), transparent 44%),
            radial-gradient(circle at 12% 85%, rgba(255, 255, 255, 0.55), transparent 44%),
            linear-gradient(180deg, #E8E9E1 0%, #E1E2DA 55%, #DBDCD3 100%) !important;
        color: var(--ink-primary);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}

    /* Remove all default Streamlit chrome & bottom bar */
    #MainMenu, footer {{ visibility: hidden; display: none; }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 2.2rem !important;
    }}
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {{
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding-top: 0.25rem !important;
        padding-bottom: 1.1rem !important;
    }}

    .block-container {{
        max-width: 820px;
        margin: 0 auto;
    }}

    {empty_lock_css}

    /* ── Clean ChatGPT/Claude-Style Frosted Sidebar ──────────────────────── */
    section[data-testid="stSidebar"] {{
        background: rgba(244, 244, 239, 0.82) !important;
        backdrop-filter: blur(24px) !important;
        -webkit-backdrop-filter: blur(24px) !important;
        border-right: 1px solid var(--soft-line) !important;
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.1rem !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: var(--soft-line) !important;
        margin: 0.9rem 0 !important;
    }}

    .sidebar-brand {{
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.85rem;
        padding: 0 0.15rem;
    }}
    .brand-orb {{
        width: 24px; height: 24px; border-radius: 50%;
        background: radial-gradient(circle at 35% 28%, #FFB199 0%, #FF5722 58%, #2C2224 100%);
        box-shadow: 0 4px 12px rgba(255, 74, 28, 0.35);
    }}
    .brand-name {{
        font-weight: 700;
        font-size: 1.05rem;
        letter-spacing: -0.02em;
        color: var(--ink-primary);
    }}
    .sidebar-section-label {{
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        color: var(--ink-secondary);
        margin: 0.2rem 0 0.5rem 0.15rem;
    }}

    /* Sidebar Upload Dropzone (light frosted glass) */
    [data-testid="stFileUploaderDropzone"] {{
        background: rgba(255, 255, 255, 0.78) !important;
        border: 1.5px dashed rgba(255, 74, 28, 0.38) !important;
        border-radius: 16px !important;
        padding: 0.85rem 0.75rem !important;
        transition: all 0.2s ease;
    }}
    [data-testid="stFileUploaderDropzone"]:hover {{
        background: #FFFFFF !important;
        border-color: var(--ember-core) !important;
        box-shadow: 0 8px 20px rgba(255, 74, 28, 0.1) !important;
    }}
    [data-testid="stFileUploaderDropzone"] div,
    [data-testid="stFileUploaderDropzone"] span,
    [data-testid="stFileUploaderDropzone"] small {{
        color: var(--ink-secondary) !important;
    }}
    [data-testid="stFileUploaderDropzone"] button {{
        background: #FFFFFF !important;
        color: var(--ink-primary) !important;
        border: 1px solid rgba(29, 26, 24, 0.14) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}

    /* Compact Sidebar Status Footer */
    .sidebar-status {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.55rem 0.75rem;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.95);
        font-size: 0.76rem;
        color: var(--ink-secondary);
        margin-top: 0.4rem;
    }}
    .status-left {{
        display: inline-flex;
        align-items: center;
        gap: 0.42rem;
        font-weight: 600;
        color: var(--ink-primary);
    }}
    .dot-live {{
        width: 8px; height: 8px; border-radius: 50%;
        background: #10B981;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18);
    }}
    .dot-off {{
        width: 8px; height: 8px; border-radius: 50%;
        background: #F59E0B;
    }}

    /* ── Centerpiece 3D Animated Living Ember Orb (Zero-Scroll Hero) ─────── */
    .orb-stage {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 3.2rem 1rem 1.35rem 1rem;
        text-align: center;
        perspective: 1000px;
        animation: stageEnter 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    @keyframes stageEnter {{
        from {{ opacity: 0; transform: translateY(14px) scale(0.97); }}
        to   {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}

    .orb-shell {{
        position: relative;
        width: 172px;
        height: 172px;
        border-radius: 50%;
        padding: 11px;
        background: radial-gradient(circle at 35% 25%, #FFB199 0%, #FF6A45 48%, #FF3D00 100%);
        box-shadow:
            0 22px 48px rgba(255, 74, 28, 0.28),
            0 10px 22px rgba(29, 26, 24, 0.14),
            inset 0 2px 10px rgba(255, 255, 255, 0.7),
            inset 0 -5px 14px rgba(196, 38, 0, 0.42);
        animation: orbFloat 5.6s ease-in-out infinite, orbHalo 4.2s ease-in-out infinite alternate;
        transform-style: preserve-3d;
        transition: transform 0.35s ease;
    }}
    .orb-shell:hover {{
        transform: scale(1.05) rotateX(6deg) rotateY(-6deg);
    }}
    .orb-core {{
        position: relative;
        width: 100%;
        height: 100%;
        border-radius: 50%;
        overflow: hidden;
        background: radial-gradient(circle at 50% 68%, #47393B 0%, #2C2224 55%, #1A1416 100%);
        box-shadow: inset 0 8px 20px rgba(0, 0, 0, 0.42), inset 0 -8px 18px rgba(255, 92, 42, 0.22);
    }}
    .orb-ember-layer {{
        position: absolute;
        top: -22%; left: -25%;
        width: 150%; height: 82%;
        background: radial-gradient(ellipse at 52% 88%, #FF8A3D 0%, #FF4500 42%, #D92600 80%, #9E1400 100%);
        border-radius: 42% 58% 48% 52% / 54% 46% 58% 42%;
        filter: blur(5px);
        animation: emberWave 6.5s ease-in-out infinite alternate;
    }}
    .orb-ember-glow {{
        position: absolute;
        top: 6%; left: -15%;
        width: 130%; height: 60%;
        background: radial-gradient(ellipse at 50% 78%, rgba(255, 165, 92, 0.85) 0%, rgba(255, 72, 20, 0.65) 48%, transparent 78%);
        border-radius: 55% 45% 52% 48% / 44% 56% 44% 56%;
        filter: blur(7px);
        animation: emberDrift 8.2s ease-in-out infinite alternate-reverse;
    }}
    .orb-dark-crest {{
        position: absolute;
        bottom: -26%; left: -20%;
        width: 140%; height: 74%;
        background: radial-gradient(ellipse at 50% 18%, rgba(92, 78, 82, 0.55) 0%, rgba(44, 34, 37, 0.94) 38%, #1C1517 85%);
        border-radius: 48% 52% 44% 56% / 36% 42% 58% 64%;
        filter: blur(4px);
        animation: darkWave 7.4s ease-in-out infinite alternate;
    }}
    .orb-glass-sheen {{
        position: absolute;
        inset: 0;
        border-radius: 50%;
        background:
            radial-gradient(circle at 32% 20%, rgba(255, 255, 255, 0.4) 0%, rgba(255, 255, 255, 0.08) 26%, transparent 52%),
            radial-gradient(circle at 50% 54%, rgba(255, 255, 255, 0.24) 0%, transparent 16%);
    }}
    .orb-shadow {{
        width: 120px; height: 18px;
        margin-top: 0.95rem;
        border-radius: 50%;
        background: radial-gradient(ellipse at center, rgba(29, 26, 24, 0.2) 0%, rgba(255, 74, 28, 0.09) 45%, transparent 75%);
        filter: blur(4px);
        animation: shadowBreathe 5.6s ease-in-out infinite;
    }}

    @keyframes orbFloat {{
        0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
        50%      {{ transform: translateY(-9px) rotate(1.5deg); }}
    }}
    @keyframes shadowBreathe {{
        0%, 100% {{ transform: scale(1); opacity: 0.9; }}
        50%      {{ transform: scale(0.84); opacity: 0.55; }}
    }}
    @keyframes orbHalo {{
        0%   {{ box-shadow: 0 20px 44px rgba(255, 74, 28, 0.24), 0 10px 22px rgba(29, 26, 24, 0.14), inset 0 2px 10px rgba(255, 255, 255, 0.68); }}
        100% {{ box-shadow: 0 26px 60px rgba(255, 74, 28, 0.38), 0 12px 26px rgba(29, 26, 24, 0.16), inset 0 2px 14px rgba(255, 255, 255, 0.78); }}
    }}
    @keyframes emberWave {{
        0%   {{ transform: translateY(0px) rotate(-4deg) scale(1); border-radius: 42% 58% 48% 52% / 54% 46% 58% 42%; }}
        50%  {{ transform: translateY(7px) rotate(5deg) scale(1.05); border-radius: 54% 46% 58% 42% / 44% 56% 48% 52%; }}
        100% {{ transform: translateY(-4px) rotate(-2deg) scale(0.98); border-radius: 46% 54% 42% 58% / 58% 42% 54% 46%; }}
    }}
    @keyframes emberDrift {{
        0%   {{ transform: translateX(-7px) translateY(2px) scale(1); }}
        50%  {{ transform: translateX(9px) translateY(8px) scale(1.08); }}
        100% {{ transform: translateX(-4px) translateY(-3px) scale(0.96); }}
    }}
    @keyframes darkWave {{
        0%   {{ transform: translateY(0px) rotate(3deg) scale(1); }}
        50%  {{ transform: translateY(-6px) rotate(-4deg) scale(1.04); }}
        100% {{ transform: translateY(4px) rotate(2deg) scale(0.99); }}
    }}

    .orb-title {{
        margin-top: 0.75rem;
        font-size: 1.55rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ink-primary);
    }}
    .orb-sub {{
        margin-top: 0.3rem;
        font-size: 0.92rem;
        color: var(--ink-secondary);
        max-width: 440px;
    }}

    /* ── 3D Tactile Glass Buttons ────────────────────────────────────────── */
    .stButton > button {{
        border-radius: 14px !important;
        padding: 0.62rem 1rem !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        color: var(--ink-primary) !important;
        background: var(--glass-strong) !important;
        backdrop-filter: blur(14px) !important;
        border: 1px solid rgba(255, 255, 255, 0.95) !important;
        box-shadow:
            0 3px 0 rgba(196, 194, 185, 0.68),
            0 8px 18px rgba(29, 26, 24, 0.06),
            inset 0 1px 0 #FFFFFF !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease !important;
    }}
    .stButton > button:hover:not(:disabled) {{
        transform: translateY(-2px) !important;
        background: #FFFFFF !important;
        border-color: rgba(255, 74, 28, 0.4) !important;
        box-shadow:
            0 5px 0 rgba(255, 74, 28, 0.2),
            0 14px 24px rgba(255, 74, 28, 0.11) !important;
    }}
    .stButton > button:active:not(:disabled) {{
        transform: translateY(2px) !important;
        box-shadow: 0 1px 0 rgba(196, 194, 185, 0.8) !important;
    }}

    /* Primary Molten Ember 3D Button */
    button[kind="primary"] {{
        background: linear-gradient(135deg, #FF5526 0%, #FF784E 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.35) !important;
        box-shadow:
            0 4px 0 #C4320A,
            0 12px 22px rgba(255, 74, 28, 0.28),
            inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
    }}
    button[kind="primary"], button[kind="primary"] * {{
        color: #FFFFFF !important;
    }}
    button[kind="primary"]:hover:not(:disabled) {{
        background: linear-gradient(135deg, #FF4716 0%, #FF6B3D 100%) !important;
        box-shadow:
            0 6px 0 #C4320A,
            0 16px 28px rgba(255, 74, 28, 0.36) !important;
    }}
    button[kind="primary"]:disabled {{
        opacity: 0.48 !important;
        box-shadow: 0 2px 0 #C4320A !important;
    }}

    /* ── Real Chatbot Message Bubbles (User Right / Assistant Left) ──────── */
    .msg-row-user {{
        display: flex;
        justify-content: flex-end;
        margin: 0.85rem 0;
        animation: stageEnter 0.28s ease-out both;
    }}
    .bubble-user {{
        max-width: 76%;
        padding: 0.85rem 1.15rem;
        border-radius: 20px 20px 6px 20px;
        background: linear-gradient(135deg, #272220 0%, #1B1816 100%);
        color: #FAF9F6;
        font-size: 0.94rem;
        line-height: 1.55;
        box-shadow: 0 10px 24px rgba(29, 26, 24, 0.16);
    }}
    .msg-time {{
        font-size: 0.7rem;
        opacity: 0.58;
        margin-top: 0.35rem;
        text-align: right;
    }}

    .msg-row-bot {{
        display: flex;
        align-items: flex-start;
        gap: 0.75rem;
        margin: 0.95rem 0 0.35rem 0;
        animation: stageEnter 0.32s ease-out both;
    }}
    .bot-avatar {{
        flex-shrink: 0;
        width: 34px; height: 34px;
        border-radius: 50%;
        margin-top: 2px;
        background: radial-gradient(circle at 36% 28%, #FFB199 0%, #FF4D1A 52%, #241C1E 100%);
        box-shadow: 0 6px 14px rgba(255, 74, 28, 0.28), inset 0 1px 4px rgba(255, 255, 255, 0.65);
    }}
    .bubble-bot {{
        flex: 1;
        padding: 1rem 1.25rem;
        border-radius: 6px 20px 20px 20px;
        background: var(--glass-strong);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.95);
        color: var(--ink-primary);
        font-size: 0.94rem;
        line-height: 1.62;
        box-shadow: 0 12px 28px rgba(29, 26, 24, 0.06), inset 0 1px 0 #FFFFFF;
    }}

    /* Source Evidence Cards */
    .source-card {{
        padding: 0.75rem 0.95rem;
        border-radius: 14px;
        margin-bottom: 0.5rem;
        background: rgba(255, 255, 255, 0.85);
        border: 1px solid rgba(255, 74, 28, 0.2);
    }}
    .source-meta {{
        display: flex; gap: 0.45rem; align-items: center;
        margin-bottom: 0.35rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.73rem;
    }}
    .badge-file {{
        padding: 0.14rem 0.52rem; border-radius: 999px;
        background: rgba(255, 74, 28, 0.12); color: #C2330C; font-weight: 500;
    }}
    .badge-page {{
        padding: 0.14rem 0.52rem; border-radius: 999px;
        background: rgba(29, 26, 24, 0.07); color: var(--ink-primary);
    }}
    .source-preview {{
        color: var(--ink-secondary);
        font-size: 0.82rem;
        line-height: 1.48;
    }}

    /* Indexed PDF Pill */
    .doc-pill {{
        display: flex; justify-content: space-between; align-items: center;
        padding: 0.48rem 0.72rem;
        margin-bottom: 0.4rem;
        border-radius: 11px;
        background: rgba(255, 255, 255, 0.8);
        border: 1px solid #FFFFFF;
        font-size: 0.8rem;
        color: var(--ink-primary);
    }}
    .doc-chunks {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        padding: 0.12rem 0.45rem;
        border-radius: 999px;
        background: rgba(255, 74, 28, 0.12);
        color: #C2330C;
    }}

    /* Floating Frosted Chat Input Pill */
    [data-testid="stChatInput"] {{
        max-width: 780px;
        margin: 0 auto !important;
        background: rgba(255, 255, 255, 0.88) !important;
        backdrop-filter: blur(22px) !important;
        border: 1px solid #FFFFFF !important;
        border-radius: 22px !important;
        box-shadow: 0 12px 30px rgba(29, 26, 24, 0.10), inset 0 1px 0 #FFFFFF !important;
    }}
    [data-testid="stChatInput"] > div {{ background: transparent !important; }}
    [data-testid="stChatInput"] textarea {{ color: var(--ink-primary) !important; background: transparent !important; }}
    [data-testid="stChatInput"] textarea::placeholder {{ color: var(--ink-secondary) !important; }}
    [data-testid="stChatInputSubmitButton"] {{
        background: linear-gradient(135deg, #FF5526, #FF784E) !important;
        color: #FFFFFF !important;
        border-radius: 14px !important;
    }}

    details[data-testid="stExpander"] {{
        margin-left: 2.85rem;
        margin-bottom: 0.75rem;
        background: rgba(255, 255, 255, 0.62) !important;
        border: 1px solid rgba(29, 26, 24, 0.08) !important;
        border-radius: 14px !important;
    }}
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


# ── Sidebar: Chat History + Knowledge Base + Quiet Status ─────────────────────
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-orb"></div>
            <div class="brand-name">Ember RAG</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("＋ New Chat", type="primary", use_container_width=True):
        create_new_chat()
        st.rerun()

    st.divider()
    st.markdown('<div class="sidebar-section-label">Conversations</div>', unsafe_allow_html=True)
    for cid, cdata in reversed(list(st.session_state.chats.items())):
        is_current = cid == st.session_state.active_chat_id
        prefix = "🟠 " if is_current else "💬 "
        label = prefix + cdata["title"]
        if st.button(label, key=f"chat_{cid}", use_container_width=True):
            st.session_state.active_chat_id = cid
            st.rerun()

    st.divider()
    st.markdown('<div class="sidebar-section-label">Knowledge Base (PDF)</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    if st.button("⚡ Index PDF", use_container_width=True, disabled=uploaded is None):
        with st.spinner("Indexing PDF..."):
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
                    st.success(f"Indexed {chunks} chunks.")
                else:
                    st.error(r.text)
            except requests.RequestException as exc:
                st.error(f"Backend unreachable: {exc}")

    if st.session_state.indexed_docs:
        for doc in st.session_state.indexed_docs:
            safe_name = html.escape(doc["name"])
            st.markdown(
                f"""
                <div class="doc-pill">
                    <span>{safe_name}</span>
                    <span class="doc-chunks">{doc['chunks']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()
    is_online = check_backend_health()
    dot_cls = "dot-live" if is_online else "dot-off"
    status_text = "API Online" if is_online else "API Offline"
    total_chunks = sum(d["chunks"] for d in st.session_state.indexed_docs)
    st.markdown(
        f"""
        <div class="sidebar-status">
            <span class="status-left"><span class="{dot_cls}"></span>{status_text}</span>
            <span>{len(st.session_state.indexed_docs)} PDFs · {total_chunks} ch</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Main Stage: Zero-Scroll 3D Orb on New Chat OR Real Chat Thread ────────────
current_chat = active_chat()

if not current_chat["messages"]:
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
            <div class="orb-title">How can I help with your documents?</div>
            <div class="orb-sub">
                Ask a question below — every answer is verified and grounded in your uploaded PDFs.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("📄 Summarize key points", use_container_width=True):
            st.session_state.pending_question = "Summarize the key points from the uploaded documents."
            st.rerun()
    with c2:
        if st.button("🔍 Find policies & rules", use_container_width=True):
            st.session_state.pending_question = "What are the main policies, rules, or requirements mentioned?"
            st.rerun()
    with c3:
        if st.button("🧪 Test abstention", use_container_width=True):
            st.session_state.pending_question = "What is the secret Mars colony launch date?"
            st.rerun()
else:
    for m in current_chat["messages"]:
        ts = html.escape(m.get("time", ""))
        if m["role"] == "user":
            safe_q = html.escape(m["content"]).replace("\n", "<br>")
            st.markdown(
                f"""
                <div class="msg-row-user">
                    <div class="bubble-user">
                        {safe_q}
                        <div class="msg-time">{ts}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            safe_a = html.escape(m["content"]).replace("\n", "<br>")
            st.markdown(
                f"""
                <div class="msg-row-bot">
                    <div class="bot-avatar"></div>
                    <div class="bubble-bot">
                        {safe_a}
                        <div class="msg-time">{ts}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            sources = m.get("sources")
            if sources is not None:
                with st.expander(f"📎 Sources ({len(sources)})"):
                    render_sources(sources)


# ── Chat Input Handling ───────────────────────────────────────────────────────
typed_question = st.chat_input("Message Ember RAG…")
question = typed_question or st.session_state.pending_question
st.session_state.pending_question = None

if question:
    now_str = datetime.now().strftime("%I:%M %p")
    if current_chat["title"] == "New Chat":
        short_title = question.strip()[:28]
        current_chat["title"] = short_title + ("…" if len(question.strip()) > 28 else "")

    current_chat["messages"].append(
        {"role": "user", "content": question, "time": now_str}
    )

    with st.spinner("Thinking & verifying sources..."):
        sources = []
        try:
            r = requests.post(
                f"{API}/chat", json={"question": question}, timeout=120
            )
            if r.ok:
                data = r.json()
                answer = data["answer"]
                sources = data.get("sources", [])
            else:
                answer = f"Request failed: {r.text}"
        except requests.RequestException as exc:
            answer = f"Could not reach FastAPI backend at {API}: {exc}"

    current_chat["messages"].append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources,
            "time": datetime.now().strftime("%I:%M %p"),
        }
    )
    st.rerun()
