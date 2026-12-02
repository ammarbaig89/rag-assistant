import html
import json
import re
from datetime import datetime
from uuid import uuid4
import requests
import streamlit as st
import streamlit.components.v1 as components

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="RAG Assistant",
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
if "sidebar_expanded" not in st.session_state:
    st.session_state.sidebar_expanded = False


def active_chat() -> dict:
    return st.session_state.chats[st.session_state.active_chat_id]


def create_new_chat() -> None:
    new_id = uuid4().hex[:8]
    st.session_state.chats[new_id] = {"title": "New Chat", "messages": []}
    st.session_state.active_chat_id = new_id


def toggle_sidebar() -> None:
    st.session_state.sidebar_expanded = not st.session_state.sidebar_expanded


def select_chat(chat_id: str) -> None:
    st.session_state.active_chat_id = chat_id


@st.cache_data(ttl=15, show_spinner=False)
def check_backend_health() -> bool:
    try:
        r = requests.get(f"{API}/health", timeout=0.4)
        return r.ok and r.json().get("status") == "ok"
    except Exception:
        return False


# ── Clean Modal Dialogs (Triggered from Slim Icon Rail & Top-Right Pill) ─────
@st.dialog("Upload & Index PDF")
def open_upload_dialog():
    st.caption("Uploaded PDFs are chunked, embedded, and stored in ChromaDB.")
    uploaded = st.file_uploader("Choose a PDF file", type=["pdf"])
    if st.button("⚡ Index PDF", type="primary", use_container_width=True, disabled=uploaded is None):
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

    if st.session_state.indexed_docs:
        st.divider()
        st.markdown("**Indexed This Session**")
        for doc in st.session_state.indexed_docs:
            st.markdown(f"- `{doc['name']}` — **{doc['chunks']} chunks**")


@st.dialog("Conversations")
def open_chats_dialog():
    if st.button("＋ Start New Chat", type="primary", use_container_width=True):
        create_new_chat()
        st.rerun()
    st.divider()
    for cid, cdata in reversed(list(st.session_state.chats.items())):
        is_current = cid == st.session_state.active_chat_id
        label = ("🟠 " if is_current else "💬 ") + cdata["title"]
        if st.button(label, key=f"dlg_chat_{cid}", use_container_width=True):
            st.session_state.active_chat_id = cid
            st.rerun()


@st.dialog("System Status")
def open_status_dialog():
    online = check_backend_health()
    total_chunks = sum(d["chunks"] for d in st.session_state.indexed_docs)
    if online:
        st.success("FastAPI Backend is Online (http://127.0.0.1:8000)")
    else:
        st.warning("FastAPI Backend is Offline — run `uvicorn backend.api.main:app --reload`")
    st.markdown(
        f"""
        - **PDFs Indexed (session):** {len(st.session_state.indexed_docs)}
        - **Chunks Indexed (session):** {total_chunks}
        - **Active Chats:** {len(st.session_state.chats)}
        """
    )


is_empty_chat = len(active_chat()["messages"]) == 0

empty_lock_css = (
    """
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        overflow: hidden !important;
        height: 100vh !important;
    }
    .block-container {
        padding-top: 2.2rem !important;
        padding-bottom: 1rem !important;
    }
    """
    if is_empty_chat
    else """
    .block-container {
        padding-top: 1.8rem !important;
        padding-bottom: 9.5rem !important;
    }
    """
)

# ── Warm Alabaster Stone & Molten Ember · Slim Icon-Rail Editorial UI ────────
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {{
        --ink-primary: #1D1A18;
        --ink-muted: #B6AFA7;
        --ink-secondary: #6E6760;
        --ember-core: #FF4A1C;
        --ember-warm: #FF784E;
        --soft-line: rgba(29, 26, 24, 0.07);
    }}

    /* Airy Warm Stone canvas with delicate ember corner washes & soft micro-grid */
    .stApp, [data-testid="stAppViewContainer"] {{
        background:
            radial-gradient(circle at 18% 18%, rgba(255, 134, 86, 0.14), transparent 44%),
            radial-gradient(circle at 84% 22%, rgba(255, 178, 132, 0.14), transparent 46%),
            radial-gradient(circle at 50% 88%, rgba(255, 112, 67, 0.11), transparent 48%),
            linear-gradient(180deg, #F4F3EE 0%, #ECECE5 52%, #E5E6DE 100%) !important;
        color: var(--ink-primary);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}

    /* Subtle fading micro-grid behind center orb */
    .stApp::before {{
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        background-image:
            linear-gradient(rgba(29, 26, 24, 0.028) 1px, transparent 1px),
            linear-gradient(90deg, rgba(29, 26, 24, 0.028) 1px, transparent 1px);
        background-size: 38px 38px;
        mask-image: radial-gradient(circle at 52% 45%, rgba(0, 0, 0, 0.85) 0%, transparent 60%);
        -webkit-mask-image: radial-gradient(circle at 52% 45%, rgba(0, 0, 0, 0.85) 0%, transparent 60%);
        z-index: 0;
    }}

    /* Hide Streamlit default chrome & redundant native sidebar close button */
    #MainMenu, footer {{ visibility: hidden; display: none; }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 1.4rem !important;
    }}
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarHeader"] {{
        display: none !important;
    }}
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {{
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding-top: 0.1rem !important;
        padding-bottom: 1.35rem !important;
    }}

    .block-container {{
        max-width: 820px;
        margin: 0 auto;
        position: relative;
        z-index: 1;
    }}

    {empty_lock_css}

    iframe {{
        background: transparent !important;
        border: none !important;
    }}

    /* ── Professional Expandable Glassmorphism Sidebar ───────────────────── */
    section[data-testid="stSidebar"] {{
        width: {'244px' if st.session_state.sidebar_expanded else '70px'} !important;
        min-width: {'244px' if st.session_state.sidebar_expanded else '70px'} !important;
        max-width: {'244px' if st.session_state.sidebar_expanded else '70px'} !important;
        background: linear-gradient(
            180deg,
            rgba(255, 255, 255, 0.66) 0%,
            rgba(249, 248, 244, 0.54) 55%,
            rgba(255, 247, 242, 0.60) 100%
        ) !important;
        backdrop-filter: blur(28px) saturate(165%) !important;
        -webkit-backdrop-filter: blur(28px) saturate(165%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.92) !important;
        box-shadow:
            8px 0 30px rgba(29, 26, 24, 0.04),
            inset -1px 0 0 rgba(255, 255, 255, 0.7) !important;
        transition: width 0.22s cubic-bezier(0.22, 1, 0.36, 1), min-width 0.22s cubic-bezier(0.22, 1, 0.36, 1), max-width 0.22s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding: {'1rem 0.75rem' if st.session_state.sidebar_expanded else '1rem 0'} !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
        padding: 0 !important;
    }}
    section[data-testid="stSidebar"] .stVerticalBlock {{
        gap: 0.4rem !important;
        align-items: {'stretch' if st.session_state.sidebar_expanded else 'center'} !important;
    }}
    section[data-testid="stSidebar"] .stElementContainer {{
        width: {'100%' if st.session_state.sidebar_expanded else '42px'} !important;
        margin: {'0' if st.session_state.sidebar_expanded else '0 auto'} !important;
        display: block !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: rgba(29, 26, 24, 0.07) !important;
        width: {'100%' if st.session_state.sidebar_expanded else '28px'} !important;
        margin: 0.45rem auto !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.4 !important;
    }}
    .rail-section-title {{
        display: block;
        font-size: 0.66rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: var(--ink-secondary);
        padding: 0.35rem 0.45rem 0.55rem 0.45rem;
        margin: 0 !important;
        line-height: 1.4;
    }}

    /* Clean Professional Nav Items */
    section[data-testid="stSidebar"] .stButton {{
        width: {'100%' if st.session_state.sidebar_expanded else '42px'} !important;
    }}
    section[data-testid="stSidebar"] .stButton > button {{
        width: {'100%' if st.session_state.sidebar_expanded else '42px'} !important;
        height: {'38px' if st.session_state.sidebar_expanded else '42px'} !important;
        min-height: {'38px' if st.session_state.sidebar_expanded else '42px'} !important;
        padding: {'0 0.72rem' if st.session_state.sidebar_expanded else '0'} !important;
        border-radius: 11px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: {'flex-start' if st.session_state.sidebar_expanded else 'center'} !important;
        gap: 0.55rem !important;
        font-size: 0.83rem !important;
        font-weight: 500 !important;
        background: {'transparent' if st.session_state.sidebar_expanded else 'rgba(255, 255, 255, 0.52)'} !important;
        border: 1px solid {'transparent' if st.session_state.sidebar_expanded else 'rgba(255, 255, 255, 0.84)'} !important;
        box-shadow: {'none' if st.session_state.sidebar_expanded else '0 2px 6px rgba(29, 26, 24, 0.04)'} !important;
        color: var(--ink-primary) !important;
        transition: background 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease !important;
        outline: none !important;
    }}
    section[data-testid="stSidebar"] .stButton > button > div {{
        display: flex !important;
        align-items: center !important;
        justify-content: {'flex-start' if st.session_state.sidebar_expanded else 'center'} !important;
        width: {'100%' if st.session_state.sidebar_expanded else 'auto'} !important;
        text-align: left !important;
    }}
    section[data-testid="stSidebar"] .stButton > button:hover {{
        background: rgba(255, 255, 255, 0.86) !important;
        border-color: rgba(29, 26, 24, 0.08) !important;
        box-shadow: 0 3px 10px rgba(29, 26, 24, 0.05) !important;
        transform: none !important;
    }}
    section[data-testid="stSidebar"] .stButton > button:focus,
    section[data-testid="stSidebar"] .stButton > button:focus-visible {{
        box-shadow: none !important;
        outline: none !important;
        border-color: rgba(255, 74, 28, 0.24) !important;
    }}
    section[data-testid="stSidebar"] button[kind="primary"] {{
        background: linear-gradient(135deg, rgba(255, 92, 42, 0.14), rgba(255, 148, 102, 0.20)) !important;
        border: 1px solid rgba(255, 74, 28, 0.25) !important;
        box-shadow: 0 2px 8px rgba(255, 74, 28, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
        color: #C2330C !important;
        font-weight: 600 !important;
    }}
    section[data-testid="stSidebar"] button[kind="primary"] * {{
        color: #C2330C !important;
    }}

    /* Full-Width Expanded / 42px Collapsed Glass Status Footer */
    .rail-status {{
        width: {'100%' if st.session_state.sidebar_expanded else '42px'};
        height: 38px;
        margin: 0 auto;
        display: flex;
        align-items: center;
        justify-content: {'space-between' if st.session_state.sidebar_expanded else 'center'};
        gap: 0.5rem;
        padding: {'0 0.72rem' if st.session_state.sidebar_expanded else '0'};
        border-radius: 11px;
        background: rgba(255, 255, 255, 0.68);
        border: 1px solid rgba(255, 255, 255, 0.95);
        box-shadow: 0 2px 6px rgba(29, 26, 24, 0.04);
        font-size: 0.75rem;
        color: var(--ink-secondary);
        white-space: nowrap;
    }}
    .rail-status-left {{
        display: inline-flex; align-items: center; gap: 0.45rem;
        font-weight: 600; color: var(--ink-primary);
    }}
    .dot-live {{
        width: 8px; height: 8px; border-radius: 50%;
        background: #10B981;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2);
    }}
    .dot-off {{
        width: 8px; height: 8px; border-radius: 50%;
        background: #F59E0B;
        box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.2);
    }}

    /* ── Editorial Two-Tone Headline ABOVE the Sphere ────────────────────── */
    .hero-headline {{
        text-align: center;
        margin-top: 0.15rem;
        margin-bottom: -0.35rem;
        line-height: 1.18;
        letter-spacing: -0.03em;
        font-size: 2.15rem;
        font-weight: 700;
        animation: fadeUp 0.55s ease-out both;
    }}
    .hl-muted {{ color: var(--ink-muted); font-weight: 600; }}
    .hl-strong {{ color: var(--ink-primary); font-weight: 700; }}

    @keyframes fadeUp {{
        from {{ opacity: 0; transform: translateY(10px); }}
        to   {{ opacity: 1; transform: translateY(0); }}
    }}

    /* ── Frosted Pill Buttons (Top-Right Action + 4 Suggestion Chips) ────── */
    .stButton > button {{
        border-radius: 999px !important;
        padding: 0.48rem 0.95rem !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 500 !important;
        font-size: 0.81rem !important;
        color: var(--ink-primary) !important;
        background: rgba(255, 255, 255, 0.86) !important;
        backdrop-filter: blur(14px) !important;
        border: 1px solid rgba(255, 255, 255, 1) !important;
        box-shadow: 0 3px 12px rgba(29, 26, 24, 0.05), inset 0 1px 0 #FFFFFF !important;
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease !important;
        white-space: nowrap !important;
    }}
    .stButton > button:hover:not(:disabled) {{
        transform: translateY(-2px) !important;
        background: #FFFFFF !important;
        border-color: rgba(255, 74, 28, 0.38) !important;
        box-shadow: 0 8px 18px rgba(255, 74, 28, 0.12) !important;
    }}
    .stButton > button:active:not(:disabled) {{
        transform: translateY(1px) !important;
    }}

    /* Primary Ember Pill Button inside Dialogs */
    div[data-testid="stDialog"] button[kind="primary"] {{
        background: linear-gradient(135deg, #FF5526 0%, #FF784E 100%) !important;
        border: none !important;
        box-shadow: 0 6px 18px rgba(255, 74, 28, 0.28) !important;
    }}
    div[data-testid="stDialog"] button[kind="primary"],
    div[data-testid="stDialog"] button[kind="primary"] * {{
        color: #FFFFFF !important;
    }}

    /* ── Sculpted Single-Layer Frosted Glass Message Box (ChatGPT/Gemini Radius) */
    [data-testid="stChatInput"] {{
        max-width: 680px;
        margin: 0 auto !important;
        padding: 0.45rem 0.65rem !important;
        background: rgba(255, 255, 255, 0.88) !important;
        backdrop-filter: blur(28px) saturate(170%) !important;
        -webkit-backdrop-filter: blur(28px) saturate(170%) !important;
        border-radius: 26px !important;
        border: 1px solid rgba(255, 255, 255, 0.96) !important;
        box-shadow:
            0 18px 42px rgba(29, 26, 24, 0.08),
            0 4px 16px rgba(255, 92, 42, 0.08),
            inset 0 1px 0 rgba(255, 255, 255, 1) !important;
        transition: border-color 0.22s ease, box-shadow 0.22s ease, background 0.22s ease !important;
    }}
    [data-testid="stChatInput"]:focus-within {{
        background: rgba(255, 255, 255, 0.95) !important;
        border-color: rgba(255, 92, 42, 0.34) !important;
        box-shadow:
            0 20px 46px rgba(29, 26, 24, 0.09),
            0 0 0 4px rgba(255, 92, 42, 0.09),
            inset 0 1px 0 rgba(255, 255, 255, 1) !important;
    }}
    /* Remove EVERY inner Streamlit/BaseWeb nested box border */
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] > div > div,
    [data-testid="stChatInput"] [data-baseweb="base-input"],
    [data-testid="stChatInput"] [data-baseweb="textarea"] {{
        background: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }}
    [data-testid="stChatInput"] textarea {{
        color: var(--ink-primary) !important;
        background: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        font-size: 0.93rem !important;
        font-weight: 400 !important;
        padding: 0.45rem 0.5rem !important;
    }}
    [data-testid="stChatInput"] textarea::placeholder {{
        color: #9A938B !important;
    }}
    /* Left Attach (+) Circular Glass Button */
    [data-testid="stChatInput"] button:not([data-testid="stChatInputSubmitButton"]) {{
        width: 36px !important;
        height: 36px !important;
        border-radius: 50% !important;
        background: rgba(29, 26, 24, 0.045) !important;
        color: var(--ink-secondary) !important;
        border: 1px solid rgba(29, 26, 24, 0.06) !important;
        transition: all 0.18s ease !important;
    }}
    [data-testid="stChatInput"] button:not([data-testid="stChatInputSubmitButton"]):hover {{
        background: rgba(255, 74, 28, 0.12) !important;
        color: var(--ember-core) !important;
        border-color: rgba(255, 74, 28, 0.25) !important;
        transform: scale(1.05);
    }}
    /* Right Glossy 3D Ember Send Button */
    [data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"] {{
        width: 38px !important;
        height: 38px !important;
        border-radius: 50% !important;
        background: linear-gradient(135deg, #FF5526 0%, #FF7C50 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.35) !important;
        box-shadow:
            0 6px 16px rgba(255, 74, 28, 0.34),
            inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
        transition: transform 0.16s ease, box-shadow 0.16s ease !important;
    }}
    [data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"]:hover {{
        transform: scale(1.06) translateY(-1px) !important;
        box-shadow:
            0 8px 20px rgba(255, 74, 28, 0.42),
            inset 0 1px 0 rgba(255, 255, 255, 0.55) !important;
    }}

    /* ── Real Chatbot Message Bubbles ────────────────────────────────────── */
    .msg-row-user {{
        display: flex; flex-direction: column; align-items: flex-end; gap: 0.4rem;
        margin: 0.85rem 0;
        animation: fadeUp 0.25s ease-out both;
    }}
    .user-attach-row {{
        display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 0.4rem;
    }}
    .user-pdf-chip {{
        display: inline-flex; align-items: center; gap: 0.48rem;
        padding: 0.42rem 0.78rem;
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid rgba(29, 26, 24, 0.1);
        box-shadow: 0 6px 16px rgba(29, 26, 24, 0.07);
        font-size: 0.8rem; font-weight: 600; color: var(--ink-primary);
    }}
    .user-pdf-icon {{
        display: inline-flex; align-items: center; justify-content: center;
        width: 22px; height: 22px; border-radius: 7px;
        background: rgba(255, 74, 28, 0.14); color: #D6390F;
        font-size: 0.72rem; font-weight: 700;
    }}
    .bubble-user {{
        max-width: 76%; padding: 0.85rem 1.15rem;
        border-radius: 20px 20px 6px 20px;
        background: linear-gradient(135deg, #272220 0%, #1B1816 100%);
        color: #FAF9F6; font-size: 0.93rem; line-height: 1.55;
        box-shadow: 0 10px 24px rgba(29, 26, 24, 0.14);
    }}
    .msg-time {{ font-size: 0.69rem; opacity: 0.56; margin-top: 0.35rem; text-align: right; }}

    .msg-row-bot {{
        display: flex; align-items: flex-start; gap: 0.75rem;
        margin: 0.95rem 0 0.35rem 0;
        animation: fadeUp 0.3s ease-out both;
    }}
    .stream-cursor {{
        display: inline-block;
        width: 8px; height: 15px;
        margin-left: 3px;
        vertical-align: middle;
        border-radius: 2px;
        background: var(--ember-core);
        animation: blinkCursor 0.8s ease-in-out infinite;
    }}
    @keyframes blinkCursor {{
        0%, 100% {{ opacity: 1; }}
        50%      {{ opacity: 0.15; }}
    }}
    .stream-status {{
        color: var(--ink-secondary);
        font-size: 0.88rem;
        font-style: italic;
    }}
    .bot-avatar {{
        flex-shrink: 0; width: 34px; height: 34px; border-radius: 50%; margin-top: 2px;
        background: radial-gradient(circle at 36% 28%, #FFD2C2 0%, #FF5526 52%, #241C1E 100%);
        box-shadow: 0 6px 14px rgba(255, 74, 28, 0.26), inset 0 1px 4px rgba(255, 255, 255, 0.75);
    }}
    .bubble-bot {{
        flex: 1; padding: 1rem 1.25rem;
        border-radius: 6px 20px 20px 20px;
        background: rgba(255, 255, 255, 0.88);
        backdrop-filter: blur(18px);
        border: 1px solid #FFFFFF;
        color: var(--ink-primary); font-size: 0.93rem; line-height: 1.62;
        box-shadow: 0 12px 28px rgba(29, 26, 24, 0.06);
    }}

    .source-card {{
        padding: 0.75rem 0.95rem; border-radius: 14px; margin-bottom: 0.5rem;
        background: #FFFFFF; border: 1px solid rgba(255, 74, 28, 0.18);
    }}
    .source-meta {{
        display: flex; gap: 0.45rem; align-items: center; margin-bottom: 0.35rem;
        font-family: 'JetBrains Mono', monospace; font-size: 0.73rem;
    }}
    .badge-file {{ padding: 0.14rem 0.52rem; border-radius: 999px; background: rgba(255, 74, 28, 0.11); color: #C2330C; font-weight: 500; }}
    .badge-page {{ padding: 0.14rem 0.52rem; border-radius: 999px; background: rgba(29, 26, 24, 0.07); color: var(--ink-primary); }}
    .source-preview {{ color: var(--ink-secondary); font-size: 0.82rem; line-height: 1.48; }}

    details[data-testid="stExpander"] {{
        margin-left: 2.85rem; margin-bottom: 0.75rem;
        background: rgba(255, 255, 255, 0.68) !important;
        border: 1px solid var(--soft-line) !important;
        border-radius: 14px !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def format_markdown_html(text: str) -> str:
    """Safely convert Markdown (headings, bold, inline code, bullet lists, newlines) to clean HTML."""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`([^`]+)`", r'<code style="background:rgba(29,26,24,0.06);padding:0.1rem 0.35rem;border-radius:6px;font-size:0.86em;">\1</code>', escaped)
    lines = escaped.splitlines()
    out = []
    in_list = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("- ", "* ", "• ")):
            if not in_list:
                out.append('<ul style="margin:0.4rem 0 0.45rem 1.2rem; padding:0;">')
                in_list = True
            out.append(f'<li style="margin-bottom:0.28rem;">{stripped[2:]}</li>')
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            if stripped.startswith("### "):
                out.append(f'<div style="font-weight:700;font-size:0.98rem;margin:0.75rem 0 0.3rem 0;color:#1D1A18;">{stripped[4:]}</div>')
            elif stripped.startswith("## "):
                out.append(f'<div style="font-weight:700;font-size:1.05rem;margin:0.85rem 0 0.35rem 0;color:#1D1A18;">{stripped[3:]}</div>')
            elif stripped.startswith("# "):
                out.append(f'<div style="font-weight:700;font-size:1.12rem;margin:0.9rem 0 0.4rem 0;color:#1D1A18;">{stripped[2:]}</div>')
            else:
                out.append(line + "<br>" if line else "<br>")
    if in_list:
        out.append("</ul>")
    return "".join(out)


def render_user_message_html(content: str, timestamp: str, attachments: list[str] | None = None) -> str:
    """Render ChatGPT/Gemini-style right-aligned user bubble with optional attached PDF chips (zero-indent HTML)."""
    chips_html = ""
    if attachments:
        chips = "".join(
            f'<div class="user-pdf-chip"><span class="user-pdf-icon">PDF</span><span>{html.escape(name)}</span></div>'
            for name in attachments
        )
        chips_html = f'<div class="user-attach-row">{chips}</div>'
    safe_q = html.escape(content).replace("\n", "<br>")
    safe_ts = html.escape(timestamp)
    return (
        f'<div class="msg-row-user">'
        f'{chips_html}'
        f'<div class="bubble-user">{safe_q}<div class="msg-time">{safe_ts}</div></div>'
        f'</div>'
    )


def render_bot_message_html(body_html: str, timestamp: str = "") -> str:
    """Render frosted-glass assistant bubble (zero-indent HTML so Markdown never treats it as a code block)."""
    ts_html = f'<div class="msg-time">{html.escape(timestamp)}</div>' if timestamp else ""
    return (
        f'<div class="msg-row-bot">'
        f'<div class="bot-avatar"></div>'
        f'<div class="bubble-bot">{body_html}{ts_html}</div>'
        f'</div>'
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


# ── Expandable Glassmorphism Sidebar (Single-Rerun Instant Toggle) ───────────
with st.sidebar:
    expanded = st.session_state.sidebar_expanded

    arrow_icon = ":material/chevron_left:" if expanded else ":material/chevron_right:"
    arrow_label = "Collapse" if expanded else ""
    st.button(arrow_label, icon=arrow_icon, key="rail_toggle", on_click=toggle_sidebar)

    st.divider()

    st.button(
        "New Chat" if expanded else "",
        icon=":material/edit_square:",
        key="rail_new",
        type="primary",
        on_click=create_new_chat,
    )

    if st.button("Conversations" if expanded else "", icon=":material/forum:", key="rail_chats"):
        open_chats_dialog()

    if st.button("Knowledge Base" if expanded else "", icon=":material/upload_file:", key="rail_pdf"):
        open_upload_dialog()

    if st.button("System Status" if expanded else "", icon=":material/tune:", key="rail_status"):
        open_status_dialog()

    if expanded:
        st.divider()
        st.markdown('<div class="rail-section-title">Recent Chats</div>', unsafe_allow_html=True)
        for cid, cdata in list(reversed(list(st.session_state.chats.items())))[:5]:
            is_cur = cid == st.session_state.active_chat_id
            icon = ":material/radio_button_checked:" if is_cur else ":material/chat_bubble_outline:"
            st.button(
                cdata["title"],
                icon=icon,
                key=f"side_chat_{cid}",
                use_container_width=True,
                on_click=select_chat,
                args=(cid,),
            )

    st.divider()
    is_online = check_backend_health()
    dot_cls = "dot-live" if is_online else "dot-off"
    status_text = "API Online" if is_online else "API Offline"
    if expanded:
        st.markdown(
            f"""
            <div class="rail-status">
                <span class="rail-status-left"><span class="{dot_cls}"></span>{status_text}</span>
                <span>{len(st.session_state.indexed_docs)} PDFs</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="rail-status"><span class="{dot_cls}"></span></div>',
            unsafe_allow_html=True,
        )


# ── Interactive Crystal-Glass 3D Ember Sphere + Mirror Floor Reflection ───────
CRYSTAL_EMBER_ORB_HTML = """
<!DOCTYPE html>
<html>
<head>
<style>
  * { box-sizing: border-box; user-select: none; -webkit-user-select: none; }
  html, body {
    margin: 0; padding: 0;
    width: 100%; height: 295px;
    background: transparent;
    overflow: hidden;
  }
  canvas {
    width: 100%;
    height: 295px;
    display: block;
    cursor: grab;
    touch-action: none;
  }
  canvas:active { cursor: grabbing; }
</style>
</head>
<body>
<canvas id="orbCanvas"></canvas>
<script>
const canvas = document.getElementById('orbCanvas');
const ctx = canvas.getContext('2d');

let W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
function resize() {
  const rect = canvas.getBoundingClientRect();
  const nextW = Math.round(rect.width);
  const nextH = Math.round(rect.height);
  if (!nextW || !nextH) return;
  if (nextW === W && nextH === H) return;
  W = nextW;
  H = nextH;
  canvas.width = Math.round(W * dpr);
  canvas.height = Math.round(H * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resize();
window.addEventListener('resize', resize);
if (typeof ResizeObserver !== 'undefined') new ResizeObserver(resize).observe(canvas);

let isHolding = false, holdTime = 0;
let pointerX = 0, pointerY = 0;
let hoverX = 0, hoverY = 0, isHover = false;

let sx = 1, sy = 1, vx = 0, vy = 0;
let ox = 0, oy = 0, vox = 0, voy = 0;
let glowEnergy = 0;
let shockwaves = [], sparks = [];

const BASE_R = 84;

function getCenter() {
  return { cx: W / 2, cy: 116 };
}

function throwLight(intensity = 1) {
  const { cx, cy } = getCenter();
  const x = cx + ox, y = cy + oy;
  glowEnergy = Math.min(1.4, glowEnergy + 0.9 * intensity);

  shockwaves.push({ x, y, r: BASE_R * 0.9, maxR: BASE_R * (2.5 + 0.7 * intensity), alpha: 0.72 * intensity, width: 9 });
  shockwaves.push({ x, y, r: BASE_R * 0.75, maxR: BASE_R * (2.0 + 0.5 * intensity), alpha: 0.48 * intensity, width: 3.5 });

  const count = Math.floor(24 * intensity);
  for (let i = 0; i < count; i++) {
    const a = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35;
    const sp = (2.5 + Math.random() * 4.2) * intensity;
    sparks.push({
      x: x + Math.cos(a) * (BASE_R * 0.85),
      y: y + Math.sin(a) * (BASE_R * 0.85),
      vx: Math.cos(a) * sp,
      vy: Math.sin(a) * sp,
      r: 2.0 + Math.random() * 3.8,
      alpha: 0.95,
      hue: 10 + Math.random() * 28,
      decay: 0.019 + Math.random() * 0.015
    });
  }
}

function getLocal(e) {
  const r = canvas.getBoundingClientRect();
  return { x: e.clientX - r.left, y: e.clientY - r.top };
}

canvas.addEventListener('pointerdown', (e) => {
  const { x, y } = getLocal(e);
  const { cx, cy } = getCenter();
  if (Math.hypot(x - (cx + ox), y - (cy + oy)) <= BASE_R * 1.2) {
    canvas.setPointerCapture(e.pointerId);
    isHolding = true;
    holdTime = 0;
    pointerX = x; pointerY = y;
    throwLight(0.85);
  }
});

canvas.addEventListener('pointermove', (e) => {
  const { x, y } = getLocal(e);
  const { cx, cy } = getCenter();
  hoverX = x; hoverY = y;
  isHover = Math.hypot(x - cx, y - cy) <= BASE_R * 1.3;
  if (isHolding) { pointerX = x; pointerY = y; }
});

canvas.addEventListener('pointerleave', () => { isHover = false; });

function releaseOrb() {
  if (!isHolding) return;
  const power = Math.min(1.5, 0.85 + holdTime * 0.9);
  isHolding = false;
  vx += 0.16 * power;
  vy -= 0.15 * power;
  throwLight(power);
}
canvas.addEventListener('pointerup', releaseOrb);
canvas.addEventListener('pointercancel', releaseOrb);

function drawCrystalSphere(t, alphaMult = 1) {
  ctx.save();
  ctx.globalAlpha = alphaMult;

  ctx.beginPath();
  ctx.arc(0, 0, BASE_R, 0, Math.PI * 2);
  const shellGrad = ctx.createRadialGradient(-BASE_R * 0.34, -BASE_R * 0.38, 6, 0, 0, BASE_R * 1.05);
  shellGrad.addColorStop(0, '#FFE4D6');
  shellGrad.addColorStop(0.32, '#FF8B63');
  shellGrad.addColorStop(0.75, '#FF4A1C');
  shellGrad.addColorStop(1, '#BD2500');
  ctx.fillStyle = shellGrad;
  ctx.fill();

  ctx.save();
  ctx.beginPath();
  ctx.arc(0, 0, BASE_R - 6, 0, Math.PI * 2);
  ctx.clip();

  const bodyGrad = ctx.createRadialGradient(0, 26, 8, 0, 8, BASE_R);
  bodyGrad.addColorStop(0, '#574548');
  bodyGrad.addColorStop(0.55, '#2E2326');
  bodyGrad.addColorStop(1, '#181214');
  ctx.fillStyle = bodyGrad;
  ctx.fillRect(-BASE_R, -BASE_R, BASE_R * 2, BASE_R * 2);

  const waveY = -2 + Math.sin(t * 1.65) * 6.5 - glowEnergy * 5;
  ctx.beginPath();
  ctx.moveTo(-BASE_R * 1.2, -BASE_R * 1.2);
  ctx.lineTo(BASE_R * 1.2, -BASE_R * 1.2);
  for (let px = BASE_R * 1.2; px >= -BASE_R * 1.2; px -= 6) {
    const py = waveY
      + Math.sin(px * 0.042 + t * 2.1) * (8 + glowEnergy * 4)
      + Math.cos(px * 0.075 - t * 1.5) * 4;
    ctx.lineTo(px, py);
  }
  ctx.closePath();
  const emberGrad = ctx.createRadialGradient(
    Math.sin(t * 1.1) * 16, waveY - 14, 6,
    0, -BASE_R * 0.35, BASE_R * 1.15
  );
  emberGrad.addColorStop(0, glowEnergy > 0.35 ? '#FFF0C2' : '#FFBA7A');
  emberGrad.addColorStop(0.36, '#FF5C1E');
  emberGrad.addColorStop(0.78, '#E02800');
  emberGrad.addColorStop(1, '#941400');
  ctx.fillStyle = emberGrad;
  ctx.fill();

  const caustic = ctx.createRadialGradient(10, BASE_R * 0.62, 4, 0, BASE_R * 0.68, BASE_R * 0.72);
  caustic.addColorStop(0, `rgba(255, 198, 156, ${0.46 + glowEnergy * 0.28})`);
  caustic.addColorStop(0.5, `rgba(255, 96, 44, ${0.22 + glowEnergy * 0.2})`);
  caustic.addColorStop(1, 'rgba(255, 96, 44, 0)');
  ctx.fillStyle = caustic;
  ctx.beginPath();
  ctx.arc(0, BASE_R * 0.62, BASE_R * 0.72, 0, Math.PI * 2);
  ctx.fill();

  ctx.save();
  ctx.rotate(-0.62);
  ctx.beginPath();
  ctx.ellipse(-6, -BASE_R * 0.56, BASE_R * 0.44, BASE_R * 0.18, 0, 0, Math.PI * 2);
  const spec1 = ctx.createLinearGradient(0, -BASE_R * 0.74, 0, -BASE_R * 0.36);
  spec1.addColorStop(0, 'rgba(255, 255, 255, 0.88)');
  spec1.addColorStop(0.55, 'rgba(255, 255, 255, 0.26)');
  spec1.addColorStop(1, 'rgba(255, 255, 255, 0)');
  ctx.fillStyle = spec1;
  ctx.fill();
  ctx.restore();

  ctx.save();
  ctx.rotate(0.72);
  ctx.beginPath();
  ctx.ellipse(BASE_R * 0.62, 6, BASE_R * 0.08, BASE_R * 0.34, 0, 0, Math.PI * 2);
  ctx.fillStyle = 'rgba(255, 255, 255, 0.42)';
  ctx.fill();
  ctx.restore();

  ctx.restore();

  ctx.beginPath();
  ctx.arc(0, 0, BASE_R - 1, 0, Math.PI * 2);
  ctx.strokeStyle = `rgba(255, 255, 255, ${0.62 + glowEnergy * 0.3})`;
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.restore();
}

let last = performance.now();
function animate(now) {
  resize();
  if (!W || !H) { requestAnimationFrame(animate); return; }
  const dt = Math.min(0.035, (now - last) / 1000);
  last = now;
  const t = now * 0.001;
  const { cx, cy } = getCenter();

  let targetSX = 1, targetSY = 1, targetOX = 0, targetOY = 0;
  if (isHolding) {
    holdTime += dt;
    const sq = Math.min(0.22, 0.09 + holdTime * 0.2);
    const tremor = holdTime > 0.35 ? Math.sin(t * 40) * 0.012 : 0;
    targetSX = 1 + sq + tremor;
    targetSY = 1 - sq * 0.92 - tremor;
    targetOX = Math.max(-32, Math.min(32, (pointerX - cx) * 0.36));
    targetOY = Math.max(-22, Math.min(22, (pointerY - cy) * 0.36));
    glowEnergy = Math.min(1.25, glowEnergy + dt * 1.2);
    if (Math.random() < 0.32) {
      const a = Math.random() * Math.PI * 2;
      sparks.push({
        x: cx + ox + Math.cos(a) * BASE_R * 0.9,
        y: cy + oy + Math.sin(a) * BASE_R * 0.9,
        vx: Math.cos(a) * (1.2 + Math.random() * 1.8),
        vy: Math.sin(a) * (1.2 + Math.random() * 1.8) - 0.5,
        r: 1.8 + Math.random() * 2.5,
        alpha: 0.85, hue: 14 + Math.random() * 24, decay: 0.028
      });
    }
  } else {
    if (isHover) {
      targetSX = 1.03; targetSY = 1.03;
      targetOX = (hoverX - cx) * 0.05;
      targetOY = (hoverY - cy) * 0.05;
    }
    glowEnergy = Math.max(0, glowEnergy - dt * 1.4);
  }

  vx += ((targetSX - sx) * 150 - vx * 12) * dt;
  vy += ((targetSY - sy) * 150 - vy * 12) * dt;
  sx += vx * dt; sy += vy * dt;

  vox += ((targetOX - ox) * 110 - vox * 11) * dt;
  voy += ((targetOY - oy) * 110 - voy * 11) * dt;
  ox += vox * dt; oy += voy * dt;

  ctx.clearRect(0, 0, W, H);

  const floatY = Math.sin(t * 1.5) * 5;
  const x = cx + ox;
  const y = cy + oy + floatY;

  ctx.save();
  const auraR = BASE_R * (1.42 + glowEnergy * 0.65);
  const aura = ctx.createRadialGradient(x, y, BASE_R * 0.4, x, y, auraR);
  aura.addColorStop(0, `rgba(255, 118, 64, ${0.32 + glowEnergy * 0.35})`);
  aura.addColorStop(0.55, `rgba(255, 74, 28, ${0.11 + glowEnergy * 0.2})`);
  aura.addColorStop(1, 'rgba(255, 74, 28, 0)');
  ctx.fillStyle = aura;
  ctx.beginPath();
  ctx.arc(x, y, auraR, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Draw mirror reflection on transparent canvas, then erase bottom smoothly with destination-out (zero box seam!)
  ctx.save();
  const reflectY = cy + BASE_R * 2 + 8 - floatY * 0.45;
  ctx.translate(x, reflectY);
  ctx.scale(sx, -sy);
  drawCrystalSphere(t, 0.28);
  ctx.restore();

  ctx.save();
  ctx.globalCompositeOperation = 'destination-out';
  const eraseStart = cy + BASE_R + 2;
  const eraseEnd = cy + BASE_R + 68;
  const eraseGrad = ctx.createLinearGradient(0, eraseStart, 0, eraseEnd);
  eraseGrad.addColorStop(0, 'rgba(0, 0, 0, 0.14)');
  eraseGrad.addColorStop(0.65, 'rgba(0, 0, 0, 0.82)');
  eraseGrad.addColorStop(1, 'rgba(0, 0, 0, 1)');
  ctx.fillStyle = eraseGrad;
  ctx.fillRect(0, eraseStart, W + 20, H - eraseStart + 40);
  ctx.restore();

  for (let i = shockwaves.length - 1; i >= 0; i--) {
    const sw = shockwaves[i];
    sw.r += (sw.maxR - sw.r) * 0.11 + 2.2;
    sw.alpha *= 0.91;
    if (sw.alpha < 0.02) { shockwaves.splice(i, 1); continue; }
    ctx.save();
    ctx.strokeStyle = `rgba(255, 102, 48, ${sw.alpha})`;
    ctx.lineWidth = sw.width * sw.alpha;
    ctx.beginPath();
    ctx.arc(sw.x, sw.y, sw.r, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  for (let i = sparks.length - 1; i >= 0; i--) {
    const p = sparks[i];
    p.x += p.vx; p.y += p.vy;
    p.vx *= 0.96; p.vy *= 0.96;
    p.alpha -= p.decay;
    if (p.alpha <= 0) { sparks.splice(i, 1); continue; }
    ctx.save();
    const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 2.4);
    g.addColorStop(0, `hsla(${p.hue}, 100%, 72%, ${p.alpha})`);
    g.addColorStop(1, `hsla(${p.hue}, 100%, 55%, 0)`);
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r * 2.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  ctx.save();
  ctx.translate(x, y);
  ctx.scale(sx, sy);
  drawCrystalSphere(t, 1);
  ctx.restore();

  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);
</script>
</body>
</html>
"""

# ── Read Chat Input First (So New Messages Immediately Hide Empty-State Hero) ─
current_chat = active_chat()

submission = st.chat_input(
    "Ask me anything…",
    accept_file=True,
    file_type=["pdf"],
)

typed_question = None
attached_files = []
if submission is not None:
    if isinstance(submission, str):
        typed_question = submission.strip()
    else:
        typed_question = (submission.text or "").strip()
        attached_files = list(submission.files or [])

# Ingest any PDF attached directly inside the message box
attached_names: list[str] = []
if attached_files:
    for pdf_file in attached_files:
        with st.spinner(f"Indexing {pdf_file.name}..."):
            try:
                resp = requests.post(
                    f"{API}/ingest",
                    files={"file": (pdf_file.name, pdf_file.getvalue(), "application/pdf")},
                    timeout=120,
                )
                if resp.ok:
                    chunks = resp.json()["chunks_indexed"]
                    st.session_state.indexed_docs.append(
                        {"name": pdf_file.name, "chunks": chunks}
                    )
                    attached_names.append(pdf_file.name)
                    st.toast(f"Indexed {chunks} chunks from {pdf_file.name}", icon="✅")
                else:
                    st.toast(f"Failed to index {pdf_file.name}: {resp.text}", icon="⚠️")
            except requests.RequestException as exc:
                st.toast(f"Backend unreachable: {exc}", icon="⚠️")

question = typed_question or st.session_state.pending_question
st.session_state.pending_question = None

# If user attached PDF(s) and pressed Send without typing, auto-summarize them cleanly
if not question and attached_names:
    question = "Summarize the key points from the uploaded document."

# ── Main Stage: Editorial Hero (only when truly empty & no incoming question) ─
if not current_chat["messages"] and not question:
    st.markdown(
        '<div class="hero-headline">'
        '<span class="hl-muted">Ask Your</span> <span class="hl-strong">Documents</span><br>'
        '<span class="hl-muted">Get</span> <span class="hl-strong">Verified Answers</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    components.html(CRYSTAL_EMBER_ORB_HTML, height=295, scrolling=False)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("📄 Summarize PDF", use_container_width=True):
            st.session_state.pending_question = "Summarize the key points from the uploaded documents."
            st.rerun()
    with c2:
        if st.button("⚖️ Key Policies", use_container_width=True):
            st.session_state.pending_question = "What are the main policies, rules, or requirements mentioned?"
            st.rerun()
    with c3:
        if st.button("🔎 Extract Facts", use_container_width=True):
            st.session_state.pending_question = "List the most important dates, numbers, and facts from the documents."
            st.rerun()
    with c4:
        if st.button("🧪 Test Abstention", use_container_width=True):
            st.session_state.pending_question = "What is the secret Mars colony launch date?"
            st.rerun()
else:
    # Render existing conversation history
    for m in current_chat["messages"]:
        ts = m.get("time", "")
        if m["role"] == "user":
            st.markdown(
                render_user_message_html(m["content"], ts, m.get("attachments")),
                unsafe_allow_html=True,
            )
        else:
            safe_a = format_markdown_html(m["content"])
            st.markdown(
                render_bot_message_html(safe_a, ts),
                unsafe_allow_html=True,
            )
            sources = m.get("sources")
            if sources is not None:
                with st.expander(f"📎 Sources ({len(sources)})"):
                    render_sources(sources)

# ── Stream New Question Live via SSE ──────────────────────────────────────────
if question:
    now_str = datetime.now().strftime("%I:%M %p")
    if current_chat["title"] == "New Chat":
        short_title = question.strip()[:28]
        current_chat["title"] = short_title + ("…" if len(question.strip()) > 28 else "")

    current_chat["messages"].append(
        {
            "role": "user",
            "content": question,
            "time": now_str,
            "attachments": attached_names,
        }
    )

    st.markdown(
        render_user_message_html(question, now_str, attached_names),
        unsafe_allow_html=True,
    )

    live_slot = st.empty()

    def render_live_bubble(body_html: str) -> None:
        live_slot.markdown(render_bot_message_html(body_html), unsafe_allow_html=True)

    render_live_bubble('<span class="stream-status">Connecting…</span><span class="stream-cursor"></span>')

    answer_parts: list[str] = []
    sources: list[dict] = []

    try:
        with requests.post(
            f"{API}/chat/stream",
            json={"question": question},
            stream=True,
            timeout=120,
        ) as resp:
            if not resp.ok:
                answer_parts.append(f"Request failed: {resp.text}")
            else:
                for raw_line in resp.iter_lines(decode_unicode=True):
                    if not raw_line or not raw_line.startswith("data: "):
                        continue
                    event = json.loads(raw_line[6:])
                    etype = event.get("type")
                    if etype == "status":
                        msg = html.escape(event.get("message", "Thinking…"))
                        render_live_bubble(
                            f'<span class="stream-status">{msg}</span><span class="stream-cursor"></span>'
                        )
                    elif etype == "sources":
                        sources = event.get("sources", [])
                    elif etype == "token":
                        answer_parts.append(event.get("text", ""))
                        rendered = format_markdown_html("".join(answer_parts))
                        render_live_bubble(f'{rendered}<span class="stream-cursor"></span>')
                    elif etype == "error":
                        answer_parts.append(f"Error: {event.get('message', 'Unknown error')}")
                        break
                    elif etype == "done":
                        break
    except requests.RequestException as exc:
        answer_parts.append(f"Could not reach FastAPI backend at {API}: {exc}")

    final_answer = "".join(answer_parts).strip() or "No response generated."
    current_chat["messages"].append(
        {
            "role": "assistant",
            "content": final_answer,
            "sources": sources,
            "time": datetime.now().strftime("%I:%M %p"),
        }
    )
    st.rerun()
elif attached_files:
    st.rerun()
