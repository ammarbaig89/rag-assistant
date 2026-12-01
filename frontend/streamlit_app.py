import html
from datetime import datetime
from uuid import uuid4
import requests
import streamlit as st
import streamlit.components.v1 as components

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

    /* ── Centerpiece Interactive 3D Orb Stage (Zero-Scroll Hero) ─────────── */
    iframe {{
        background: transparent !important;
        border: none !important;
    }}
    .hero-copy {{
        text-align: center;
        margin-top: -0.35rem;
        margin-bottom: 1.25rem;
        animation: stageEnter 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}
    .orb-title {{
        font-size: 1.52rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ink-primary);
    }}
    .orb-sub {{
        margin: 0.3rem auto 0 auto;
        font-size: 0.91rem;
        color: var(--ink-secondary);
        max-width: 450px;
    }}

    @keyframes stageEnter {{
        from {{ opacity: 0; transform: translateY(14px) scale(0.97); }}
        to   {{ opacity: 1; transform: translateY(0) scale(1); }}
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


# ── Main Stage: Interactive 3D Squeezable Light-Throwing Orb OR Chat Thread ──
INTERACTIVE_ORB_HTML = """
<!DOCTYPE html>
<html>
<head>
<style>
  * { box-sizing: border-box; user-select: none; -webkit-user-select: none; }
  html, body {
    margin: 0; padding: 0;
    width: 100%; height: 270px;
    background: transparent;
    overflow: hidden;
    display: flex; align-items: center; justify-content: center;
  }
  canvas {
    width: 100%;
    height: 270px;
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
  W = canvas.clientWidth;
  H = canvas.clientHeight;
  canvas.width = W * dpr;
  canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resize();
window.addEventListener('resize', resize);

// Spring physics state for hold / squeeze / drag / release bounce
let isHolding = false;
let holdTime = 0;
let pointerX = 0, pointerY = 0;
let hoverX = 0, hoverY = 0, isHover = false;

let sx = 1, sy = 1, vx = 0, vy = 0;         // squash & stretch springs
let ox = 0, oy = 0, vox = 0, voy = 0;      // elastic drag offset
let glowEnergy = 0;                         // 0..1 extra radiance
let shockwaves = [];
let sparks = [];

const BASE_R = 82;

function getCenter() {
  return { cx: W / 2, cy: H / 2 - 4 };
}

function throwLight(intensity = 1) {
  const { cx, cy } = getCenter();
  const x = cx + ox;
  const y = cy + oy;
  glowEnergy = Math.min(1.4, glowEnergy + 0.9 * intensity);

  // Expanding translucent light shockwaves
  shockwaves.push({ x, y, r: BASE_R * 0.85, maxR: BASE_R * (2.6 + 0.8 * intensity), alpha: 0.78 * intensity, width: 10 });
  shockwaves.push({ x, y, r: BASE_R * 0.7, maxR: BASE_R * (2.1 + 0.5 * intensity), alpha: 0.55 * intensity, width: 4 });

  // Radiant ember light sparks thrown outward
  const count = Math.floor(24 * intensity);
  for (let i = 0; i < count; i++) {
    const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35;
    const speed = (2.6 + Math.random() * 4.4) * intensity;
    sparks.push({
      x: x + Math.cos(angle) * (BASE_R * 0.82),
      y: y + Math.sin(angle) * (BASE_R * 0.82),
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      r: 2.2 + Math.random() * 4.2,
      alpha: 0.95,
      hue: 10 + Math.random() * 28,
      decay: 0.018 + Math.random() * 0.016
    });
  }
}

function getLocalCoords(e) {
  const rect = canvas.getBoundingClientRect();
  return { x: e.clientX - rect.left, y: e.clientY - rect.top };
}

canvas.addEventListener('pointerdown', (e) => {
  const { x, y } = getLocalCoords(e);
  const { cx, cy } = getCenter();
  const dist = Math.hypot(x - (cx + ox), y - (cy + oy));
  if (dist <= BASE_R * 1.25) {
    canvas.setPointerCapture(e.pointerId);
    isHolding = true;
    holdTime = 0;
    pointerX = x;
    pointerY = y;
    throwLight(0.85);
  }
});

canvas.addEventListener('pointermove', (e) => {
  const { x, y } = getLocalCoords(e);
  const { cx, cy } = getCenter();
  hoverX = x; hoverY = y;
  isHover = Math.hypot(x - cx, y - cy) <= BASE_R * 1.35;
  if (isHolding) {
    pointerX = x;
    pointerY = y;
  }
});

canvas.addEventListener('pointerleave', () => { isHover = false; });

function releaseOrb() {
  if (!isHolding) return;
  const power = Math.min(1.5, 0.85 + holdTime * 0.9);
  isHolding = false;
  // Elastic snap-out impulse
  vx += 0.18 * power;
  vy -= 0.16 * power;
  throwLight(power);
}

canvas.addEventListener('pointerup', releaseOrb);
canvas.addEventListener('pointercancel', releaseOrb);

function drawBlobPath(radius, t, squeezeAmt, tiltAngle) {
  const points = 72;
  ctx.beginPath();
  for (let i = 0; i <= points; i++) {
    const a = (i / points) * Math.PI * 2;
    // Organic multi-harmonic morphing blob waves
    const w1 = Math.sin(a * 3 + t * 1.45) * (2.6 + squeezeAmt * 4.5);
    const w2 = Math.cos(a * 4 - t * 1.9) * (1.8 + squeezeAmt * 3.0);
    const w3 = Math.sin(a * 2 + t * 0.9 + tiltAngle) * (2.2 + squeezeAmt * 2.5);
    const r = radius + w1 + w2 + w3;
    const px = Math.cos(a) * r;
    const py = Math.sin(a) * r;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
}

let last = performance.now();
function animate(now) {
  const dt = Math.min(0.035, (now - last) / 1000);
  last = now;
  const t = now * 0.001;

  const { cx, cy } = getCenter();

  // Target squash/stretch & drag offset
  let targetSX = 1, targetSY = 1, targetOX = 0, targetOY = 0;
  if (isHolding) {
    holdTime += dt;
    const squeeze = Math.min(0.24, 0.10 + holdTime * 0.22);
    // Squeeze inward vertically and bulge horizontally + subtle tremor at max squeeze
    const tremor = holdTime > 0.35 ? Math.sin(t * 42) * 0.015 : 0;
    targetSX = 1 + squeeze + tremor;
    targetSY = 1 - squeeze * 0.92 - tremor;

    // Elastic pull toward cursor (clamped smoothly)
    const dx = pointerX - cx;
    const dy = pointerY - cy;
    targetOX = Math.max(-34, Math.min(34, dx * 0.38));
    targetOY = Math.max(-24, Math.min(24, dy * 0.38));

    glowEnergy = Math.min(1.25, glowEnergy + dt * 1.2);
    // Emit gentle rising sparks while squeezed
    if (Math.random() < 0.35) {
      const ang = Math.random() * Math.PI * 2;
      sparks.push({
        x: cx + ox + Math.cos(ang) * BASE_R * 0.9,
        y: cy + oy + Math.sin(ang) * BASE_R * 0.9,
        vx: Math.cos(ang) * (1.2 + Math.random() * 1.8),
        vy: Math.sin(ang) * (1.2 + Math.random() * 1.8) - 0.6,
        r: 1.8 + Math.random() * 2.6,
        alpha: 0.85,
        hue: 15 + Math.random() * 24,
        decay: 0.028
      });
    }
  } else {
    if (isHover) {
      targetSX = 1.035;
      targetSY = 1.035;
      targetOX = (hoverX - cx) * 0.06;
      targetOY = (hoverY - cy) * 0.06;
    }
    glowEnergy = Math.max(0, glowEnergy - dt * 1.45);
  }

  // Damped spring integration
  const k = 150, damp = 12;
  vx += ((targetSX - sx) * k - vx * damp) * dt;
  vy += ((targetSY - sy) * k - vy * damp) * dt;
  sx += vx * dt;
  sy += vy * dt;

  vox += ((targetOX - ox) * 110 - vox * 11) * dt;
  voy += ((targetOY - oy) * 110 - voy * 11) * dt;
  ox += vox * dt;
  oy += voy * dt;

  ctx.clearRect(0, 0, W, H);

  const floatY = Math.sin(t * 1.55) * 6.5;
  const x = cx + ox;
  const y = cy + oy + floatY;
  const squeezeAmt = isHolding ? Math.min(1, 0.4 + holdTime) : glowEnergy * 0.4;

  // 1. Ambient floor shadow beneath the levitating orb
  ctx.save();
  const shScale = (1 - floatY * 0.015) * sx;
  const floorGrad = ctx.createRadialGradient(x, cy + BASE_R + 28, 4, x, cy + BASE_R + 28, 72 * shScale);
  floorGrad.addColorStop(0, `rgba(29, 26, 24, ${0.18 + glowEnergy * 0.04})`);
  floorGrad.addColorStop(0.55, `rgba(255, 74, 28, ${0.09 + glowEnergy * 0.14})`);
  floorGrad.addColorStop(1, 'rgba(255, 74, 28, 0)');
  ctx.fillStyle = floorGrad;
  ctx.beginPath();
  ctx.ellipse(x, cy + BASE_R + 28, 70 * shScale, 13, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // 2. Radiant thrown-light halo behind the orb
  ctx.save();
  const auraR = BASE_R * (1.45 + glowEnergy * 0.72 + Math.sin(t * 2.1) * 0.06);
  const aura = ctx.createRadialGradient(x, y, BASE_R * 0.4, x, y, auraR);
  aura.addColorStop(0, `rgba(255, 118, 64, ${0.42 + glowEnergy * 0.36})`);
  aura.addColorStop(0.5, `rgba(255, 68, 22, ${0.16 + glowEnergy * 0.24})`);
  aura.addColorStop(1, 'rgba(255, 68, 22, 0)');
  ctx.fillStyle = aura;
  ctx.beginPath();
  ctx.arc(x, y, auraR, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // 3. Expanding light shockwaves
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

  // 4. Glowing ember sparks
  for (let i = sparks.length - 1; i >= 0; i--) {
    const p = sparks[i];
    p.x += p.vx;
    p.y += p.vy;
    p.vx *= 0.96;
    p.vy *= 0.96;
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

  // 5. Main 3D Morphing Frosted-Glass Ember Orb
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(sx, sy);

  // Outer glowing coral frosted-glass shell
  drawBlobPath(BASE_R, t, squeezeAmt, 0);
  const rimGrad = ctx.createRadialGradient(-BASE_R * 0.3, -BASE_R * 0.35, 6, 0, 0, BASE_R * 1.1);
  rimGrad.addColorStop(0, '#FFD0BE');
  rimGrad.addColorStop(0.45, '#FF6F42');
  rimGrad.addColorStop(0.85, '#FF3B08');
  rimGrad.addColorStop(1, '#CC2600');
  ctx.fillStyle = rimGrad;
  ctx.fill();

  // Clip inner core inside the morphing blob
  ctx.save();
  drawBlobPath(BASE_R - 10, t + 0.4, squeezeAmt, 0.8);
  ctx.clip();

  // Deep volcanic espresso glass core
  const coreBg = ctx.createRadialGradient(0, 26, 8, 0, 12, BASE_R);
  coreBg.addColorStop(0, '#4E3F42');
  coreBg.addColorStop(0.55, '#2A2123');
  coreBg.addColorStop(1, '#161113');
  ctx.fillStyle = coreBg;
  ctx.fillRect(-BASE_R, -BASE_R, BASE_R * 2, BASE_R * 2);

  // Flowing molten ember aurora wave (upper liquid energy)
  const waveY = -4 + Math.sin(t * 1.7) * 7 - glowEnergy * 6;
  ctx.beginPath();
  ctx.moveTo(-BASE_R * 1.2, -BASE_R * 1.2);
  ctx.lineTo(BASE_R * 1.2, -BASE_R * 1.2);
  for (let px = BASE_R * 1.2; px >= -BASE_R * 1.2; px -= 8) {
    const py = waveY
      + Math.sin(px * 0.045 + t * 2.2) * (9 + glowEnergy * 5)
      + Math.cos(px * 0.08 - t * 1.6) * 5;
    ctx.lineTo(px, py);
  }
  ctx.closePath();
  const emberGrad = ctx.createRadialGradient(
    Math.sin(t * 1.1) * 18, waveY - 12, 6,
    0, -BASE_R * 0.35, BASE_R * 1.15
  );
  emberGrad.addColorStop(0, glowEnergy > 0.4 ? '#FFE29F' : '#FFA652');
  emberGrad.addColorStop(0.35, '#FF5514');
  emberGrad.addColorStop(0.75, '#D92600');
  emberGrad.addColorStop(1, '#8F1200');
  ctx.fillStyle = emberGrad;
  ctx.fill();

  // Secondary golden-coral inner energy glow pulse
  const corePulse = ctx.createRadialGradient(
    Math.cos(t * 1.3) * 14, waveY + 4, 2,
    0, waveY, BASE_R * 0.65
  );
  corePulse.addColorStop(0, `rgba(255, 224, 178, ${0.58 + glowEnergy * 0.35})`);
  corePulse.addColorStop(0.45, `rgba(255, 94, 34, ${0.32 + glowEnergy * 0.25})`);
  corePulse.addColorStop(1, 'rgba(255, 94, 34, 0)');
  ctx.fillStyle = corePulse;
  ctx.beginPath();
  ctx.arc(0, waveY, BASE_R * 0.65, 0, Math.PI * 2);
  ctx.fill();

  // Frosted-glass top specular reflection
  const sheen = ctx.createRadialGradient(-BASE_R * 0.32, -BASE_R * 0.38, 2, -BASE_R * 0.28, -BASE_R * 0.32, BASE_R * 0.62);
  sheen.addColorStop(0, 'rgba(255, 255, 255, 0.52)');
  sheen.addColorStop(0.45, 'rgba(255, 255, 255, 0.12)');
  sheen.addColorStop(1, 'rgba(255, 255, 255, 0)');
  ctx.fillStyle = sheen;
  ctx.fillRect(-BASE_R, -BASE_R, BASE_R * 2, BASE_R * 2);

  // Subtle bright horizon bead
  const bead = ctx.createRadialGradient(0, waveY + 6, 1, 0, waveY + 6, 20);
  bead.addColorStop(0, `rgba(255, 245, 235, ${0.42 + glowEnergy * 0.3})`);
  bead.addColorStop(1, 'rgba(255, 245, 235, 0)');
  ctx.fillStyle = bead;
  ctx.beginPath();
  ctx.arc(0, waveY + 6, 20, 0, Math.PI * 2);
  ctx.fill();

  ctx.restore(); // end core clip

  // Outer crisp frosted-glass rim highlight
  drawBlobPath(BASE_R - 1, t, squeezeAmt, 0);
  ctx.strokeStyle = `rgba(255, 255, 255, ${0.48 + glowEnergy * 0.35})`;
  ctx.lineWidth = 2.2;
  ctx.stroke();

  ctx.restore();
  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);
</script>
</body>
</html>
"""

current_chat = active_chat()

if not current_chat["messages"]:
    components.html(INTERACTIVE_ORB_HTML, height=270, scrolling=False)
    st.markdown(
        """
        <div class="hero-copy">
            <div class="orb-title">How can I help with your documents?</div>
            <div class="orb-sub">
                Upload a PDF in the sidebar and send a message — every answer is verified and grounded in your files.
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
