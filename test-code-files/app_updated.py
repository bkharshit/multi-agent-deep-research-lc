import streamlit as st
import time
import os
import re
from datetime import datetime
from langchain_core.output_parsers import StrOutputParser

from agents import (
    build_search_agent,
    build_reader_agent,
    writer_prompt,
    critic_prompt,
    get_llm,
    extract_text,
    parse_critic_feedback
)
from tools import extract_sources_from_text

# ── Page Configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Synthetica · Multi-Agent Research Engine",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
# ── Stitch Design System CSS (Screen 1 & 2 Exact Match) ───────────────────────
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

/* ── Design Tokens ── */
:root {
    --bg-surface:                #051424;
    --surface-container-lowest:  #010f1f;
    --surface-container-low:     #0d1c2d;
    --surface-container:         #122131;
    --surface-container-high:    #1c2b3c;
    --surface-container-highest: #273647;
    --surface-bright:            #2c3a4c;
    --surface-variant:           #273647;
    
    --primary:                   #c0c1ff;
    --primary-container:         #8083ff;
    --on-primary:                #1000a9;
    --primary-fixed:             #e1e0ff;
    
    --secondary:                 #5de6ff;
    --secondary-container:       #00cbe6;
    --on-secondary:              #00363e;
    
    --tertiary:                  #bec6e0;
    --on-surface:                #d4e4fa;
    --on-surface-variant:        #c7c4d7;
    --outline:                   #908fa0;
    --outline-variant:           #464554;
    
    --error:                     #ffb4ab;
    --error-container:           #93000a;
    --success:                   #34d399;
}

/* ── Base Setup ── */
html, body, .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, system-ui, sans-serif !important;
    color: var(--on-surface) !important;
    background: var(--bg-surface) !important;
    -webkit-font-smoothing: antialiased;
}

/* ── Chrome Reset ── */
#MainMenu, footer { visibility: hidden !important; }
header[data-testid="stHeader"] {
    background: transparent !important;
    z-index: 100 !important;
}

.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1560px !important;
}

/* ── Material Symbols Icon Styling ── */
.material-symbols-outlined,
[data-testid="stIconMaterial"],
[class*="Material"],
span[class*="icon"],
[data-testid="collapsedControl"] *,
[data-testid="stSidebarCollapseButton"] * {
    font-family: 'Material Symbols Outlined' !important;
    font-weight: normal;
    font-style: normal;
    display: inline-block;
    line-height: 1;
    text-transform: none;
    letter-spacing: normal;
    white-space: nowrap;
    direction: ltr;
}

/* ── Sidebar Controls ── */
[data-testid="collapsedControl"], [data-testid="stSidebarCollapseButton"] {
    visibility: visible !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    color: var(--primary) !important;
    background: var(--surface-container) !important;
    border: 1px solid var(--outline-variant) !important;
    border-radius: 8px !important;
    transition: all 0.2s ease !important;
}
[data-testid="collapsedControl"] button, [data-testid="stSidebarCollapseButton"] button {
    color: var(--primary) !important;
    background: transparent !important;
    border: none !important;
}

[data-testid="stSidebar"] {
    background-color: var(--surface-container-low) !important;
    border-right: 1px solid var(--surface-container-highest) !important;
}
[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem !important;
    padding-left: 1.2rem !important;
    padding-right: 1.2rem !important;
}

/* ── Sidebar Custom Brand & Nav ── */
.stitch-sidebar-brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 1.8rem;
    padding-left: 0.2rem;
}
.stitch-brand-logo {
    width: 32px;
    height: 32px;
    background: linear-gradient(135deg, var(--primary-container) 0%, var(--primary) 100%);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--on-primary);
    font-size: 1.1rem;
    font-weight: 700;
}
.stitch-brand-text {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--on-surface);
    letter-spacing: -0.01em;
}

.nav-link-btn {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.75rem 1rem;
    border-radius: 12px;
    color: var(--on-surface-variant);
    font-size: 0.92rem;
    font-weight: 500;
    margin-bottom: 0.4rem;
    cursor: pointer;
    transition: all 0.15s ease;
    border: 1px solid transparent;
}
.nav-link-btn:hover {
    background: var(--surface-container-high);
    color: var(--on-surface);
}
.nav-link-btn.active {
    background: var(--surface-container-highest);
    color: var(--primary);
    font-weight: 600;
    border-color: var(--surface-container-high);
}

.sidebar-heading {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--outline);
    margin: 1.5rem 0 0.6rem;
    padding-left: 0.2rem;
}

/* ── Top Header (Stitch Screen 1) ── */
.stitch-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 4rem;
    padding: 0 1.5rem;
    background: rgba(5, 20, 36, 0.85);
    backdrop-filter: blur(16px);
    border-bottom: 1px solid var(--surface-container-highest);
    margin-bottom: 1rem;
    border-radius: 12px;
}
.header-search-pill {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    color: var(--on-surface-variant);
    font-size: 0.88rem;
    background: var(--surface-container-low);
    border: 1px solid var(--surface-container-highest);
    padding: 0.45rem 1rem;
    border-radius: 999px;
    width: 260px;
}
.header-user-group {
    display: flex;
    align-items: center;
    gap: 1.2rem;
}
.user-avatar-circle {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: var(--primary-container);
    color: var(--on-primary);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 600;
    font-size: 0.85rem;
    border: 1px solid var(--outline-variant);
}

/* ── Main Chat Header (Stitch Screen 1) ── */
.chat-session-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1rem 0 1.5rem;
    border-bottom: 1px solid rgba(39, 54, 71, 0.4);
    margin-bottom: 1.5rem;
}
.chat-session-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--on-surface);
    letter-spacing: -0.01em;
}
.chat-session-status {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.82rem;
    color: var(--secondary);
    margin-top: 0.25rem;
}

/* ── Chat Messages (Stitch Screen 1) ── */
.chat-feed-container {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
    margin-bottom: 2rem;
}
.user-msg-row {
    display: flex;
    gap: 1rem;
    max-width: 80%;
    margin-left: auto;
    align-items: flex-start;
}
.user-bubble {
    background: var(--primary);
    color: var(--on-primary);
    border-radius: 16px 16px 0 16px;
    padding: 1.2rem 1.4rem;
    font-size: 0.98rem;
    line-height: 1.6;
    font-weight: 500;
    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
}
.user-avatar-sm {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: var(--primary-container);
    color: var(--on-primary);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 600;
    flex-shrink: 0;
}

.system-progress-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    opacity: 0.75;
    margin: 0.5rem 0;
}
.system-progress-icon {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: var(--surface-container-high);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--secondary);
}
.system-progress-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, var(--surface-container-highest) 0%, transparent 100%);
}
.system-progress-text {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--on-surface-variant);
}

.system-response-row {
    display: flex;
    gap: 1rem;
    align-items: flex-start;
}
.system-avatar-badge {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: var(--surface-container-highest);
    border: 2px solid var(--primary);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--primary);
    flex-shrink: 0;
    box-shadow: 0 0 12px rgba(192, 193, 255, 0.25);
}
.system-response-card {
    flex: 1;
    background: var(--surface-container);
    border-radius: 16px 16px 16px 0;
    padding: 1.8rem 2rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.25);
    border: 1px solid var(--surface-container-highest);
    line-height: 1.75;
}
.system-response-card h1 {
    font-size: 1.45rem;
    font-weight: 600;
    color: var(--primary);
    border-bottom: 1px solid var(--surface-container-highest);
    padding-bottom: 0.5rem;
    margin-top: 1.2rem;
    margin-bottom: 0.6rem;
}
.system-response-card h2 {
    font-size: 1.2rem;
    font-weight: 600;
    color: var(--secondary);
    margin-top: 1.2rem;
    margin-bottom: 0.5rem;
}
.system-response-card h3 {
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--on-surface);
    margin-top: 1rem;
    margin-bottom: 0.4rem;
}
.system-response-card p, .system-response-card li {
    color: var(--on-surface);
    font-size: 0.95rem;
}
.system-response-card strong {
    color: #ffffff;
}

/* ── Inline Citation Widget (Stitch Screen 1) ── */
.inline-citation {
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    background: var(--surface-container-high);
    border: 1px solid var(--surface-container-highest);
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    margin: 1rem 0;
}
.citation-icon {
    color: var(--tertiary);
    font-size: 1.2rem;
    margin-top: 1px;
}
.citation-title {
    font-size: 0.88rem;
    font-weight: 500;
    color: var(--on-surface);
}
.citation-sub {
    font-size: 0.76rem;
    color: var(--on-surface-variant);
    opacity: 0.85;
    margin-top: 0.15rem;
}

/* ── Right Rail Agent Workflow Panel (Stitch Screen 1) ── */
.workflow-rail {
    background: var(--surface-container-low);
    border: 1px solid var(--surface-container-highest);
    border-radius: 16px;
    overflow: hidden;
}
.workflow-rail-header {
    background: var(--surface-container-lowest);
    padding: 1.2rem 1.4rem;
    border-bottom: 1px solid var(--surface-container-highest);
}
.workflow-rail-title {
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--on-surface);
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.workflow-rail-sub {
    font-size: 0.78rem;
    color: var(--on-surface-variant);
    margin-top: 0.3rem;
}
.workflow-rail-body {
    padding: 1rem;
    display: flex;
    flex-direction: column;
    gap: 0.85rem;
}

.agent-node-card {
    background: var(--surface-container);
    border: 1px solid var(--surface-container-highest);
    border-radius: 12px;
    padding: 1rem 1.15rem;
    position: relative;
    overflow: hidden;
    transition: all 0.2s ease;
}
.agent-node-card.active {
    border-left: 3px solid var(--primary);
    box-shadow: 0 0 16px rgba(192, 193, 255, 0.1);
}
.agent-node-card.done {
    border-left: 3px solid var(--success);
}
.node-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.3rem;
}
.node-left-group {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.node-icon-circle {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: var(--surface-container-highest);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9rem;
    color: var(--outline);
}
.node-title {
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--on-surface);
}
.node-timer-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 600;
    padding: 0.15rem 0.45rem;
    border-radius: 6px;
    background: var(--surface-container-lowest);
    color: var(--on-surface-variant);
    border: 1px solid var(--surface-container-highest);
}
.node-timer-tag.active {
    color: var(--secondary);
    border-color: rgba(93, 230, 255, 0.3);
}
.node-timer-tag.done {
    color: var(--success);
    border-color: rgba(52, 211, 153, 0.3);
}
.node-desc {
    font-size: 0.78rem;
    color: var(--on-surface-variant);
    line-height: 1.35;
    margin-left: 2.3rem;
}
.node-chip-row {
    display: flex;
    gap: 0.35rem;
    margin-top: 0.5rem;
    margin-left: 2.3rem;
    flex-wrap: wrap;
}
.node-source-chip {
    background: var(--surface-container-high);
    border-radius: 4px;
    padding: 0.15rem 0.45rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: var(--on-surface-variant);
}

/* ── Bottom Floating Input Bar (Stitch Screen 1) ── */
.bottom-dock-container {
    background: var(--surface-container-low);
    border: 1px solid var(--surface-container-highest);
    border-radius: 18px;
    padding: 1rem 1.2rem;
    box-shadow: 0 -10px 40px -10px rgba(0,0,0,0.4);
    margin-top: 1rem;
}

/* ── Streamlit Form Input Override ── */
.stTextInput > div > div > input {
    background: var(--surface-container-highest) !important;
    border: 1px solid var(--outline-variant) !important;
    border-radius: 12px !important;
    color: var(--on-surface) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 0.85rem 1.1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px rgba(192, 193, 255, 0.2) !important;
}
.stButton > button {
    background: var(--primary) !important;
    color: var(--on-primary) !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.65rem 1.4rem !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background: var(--primary-fixed) !important;
    box-shadow: 0 4px 14px rgba(192, 193, 255, 0.3) !important;
}

/* ── History Screen 2 (Timeline exact match) ── */
.history-view-container {
    position: relative;
    padding-left: 5rem;
    margin-top: 2rem;
}
.history-timeline-spine {
    position: absolute;
    left: 2rem;
    top: 0;
    bottom: 0;
    width: 2px;
    background: linear-gradient(180deg, rgba(192,193,255,0.4) 0%, var(--surface-container-highest) 100%);
}
.history-timeline-node {
    position: relative;
    margin-bottom: 2.5rem;
}
.history-node-bullet {
    position: absolute;
    left: -3.4rem;
    top: 1.4rem;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: var(--primary);
    border: 3px solid var(--bg-surface);
    box-shadow: 0 0 12px rgba(192, 193, 255, 0.7);
}
.history-date-label {
    position: absolute;
    left: -8rem;
    top: 1.2rem;
    width: 4rem;
    text-align: right;
}
.history-card-box {
    background: var(--surface-container);
    border: 1px solid var(--surface-container-highest);
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    transition: all 0.2s ease;
}
.history-card-box:hover {
    background: var(--surface-container-high);
    border-color: var(--primary);
}
.history-card-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: var(--on-surface);
}
.history-status-tag {
    background: rgba(192, 193, 255, 0.12);
    color: var(--primary);
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    text-transform: uppercase;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# ── Session State Setup ──────────────────────────────────────────────────────
# ══════════════════════════════════════════════════════════════════════════════
defaults = {
    "results": {},
    "step_times": {},
    "running": False,
    "done": False,
    "history": [],
    "topic_input": "",
    "active_topic": "",
    "active_nav": "Research"
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ══════════════════════════════════════════════════════════════════════════════
# ── Left Navigation Sidebar (Stitch Screen 1 & 2 Exact Match) ────────────────
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    # Stitch Brand
    st.markdown("""
    <div class="stitch-sidebar-brand">
        <div class="stitch-brand-logo">🔬</div>
        <div class="stitch-brand-text">Synthetica</div>
    </div>
    """, unsafe_allow_html=True)

    # Stitch Nav Items
    st.markdown('<div class="sidebar-heading">Navigation</div>', unsafe_allow_html=True)
    
    col_n1, col_n2 = st.columns(2)
    with col_n1:
        if st.button("🔬 Research", use_container_width=True):
            st.session_state.active_nav = "Research"
            st.rerun()
    with col_n2:
        if st.button("🕒 History", use_container_width=True):
            st.session_state.active_nav = "History"
            st.rerun()

    # Workflow Engine Config
    st.markdown('<div class="sidebar-heading">Engine Settings</div>', unsafe_allow_html=True)
    model_choice = st.selectbox(
        "Foundation Model",
        ["gemini-3.5-flash-lite", "gemini-2.5-flash", "gpt-4o-mini", "gpt-4o"],
        index=0
    )
    temperature = st.slider("Reasoning Temperature", 0.0, 0.7, 0.0, 0.1)

    # API Status Diagnostics
    st.markdown('<div class="sidebar-heading">Diagnostics</div>', unsafe_allow_html=True)
    google_active = bool(os.getenv("GOOGLE_API_KEY"))
    tavily_active = bool(os.getenv("TAVILY_API_KEY"))
    
    c_diag1, c_diag2 = st.columns(2)
    with c_diag1:
        st.markdown(f"<span style='font-size:0.75rem;color:{'#34d399' if google_active else '#ffb4ab'}'>{'●' if google_active else '○'} Google GenAI</span>", unsafe_allow_html=True)
    with c_diag2:
        st.markdown(f"<span style='font-size:0.75rem;color:{'#34d399' if tavily_active else '#ffb4ab'}'>{'●' if tavily_active else '○'} Tavily Search</span>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# ── Top Header (Stitch Screen 1 & 2 Header) ──────────────────────────────────
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="stitch-header">
 
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# ── VIEW 1: RESEARCH CHAT (Stitch Screen 1 Exact Layout) ─────────────────────
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.active_nav == "Research":
    chat_col, rail_col = st.columns([7, 3])

    with chat_col:
        # Chat Header
        active_subject = st.session_state.active_topic
        st.markdown(f"""
        <div class="chat-session-header">
            <div>
                <div class="chat-session-title">Synthesis: {active_subject}</div>
                <div class="chat-session-status">
                    <span class="material-symbols-outlined" style="font-size:16px;">check_circle</span>
                    <span>Research Session Active</span>
                </div>
            </div>
            
        </div>
        """, unsafe_allow_html=True)

        # Chat Feed
        st.markdown('<div class="chat-feed-container">', unsafe_allow_html=True)

        res = st.session_state.results
        times = st.session_state.step_times

        # If user has submitted a query
        if st.session_state.active_topic:
            # 1. User Message (Right bubble)
            st.markdown(f"""
            <div class="user-msg-row">
                <div class="user-bubble">{st.session_state.active_topic}</div>
                <div class="user-avatar-sm">HB</div>
            </div>
            """, unsafe_allow_html=True)

            # 2. System Progress Marker
            st.markdown("""
            <div class="system-progress-row">
                <div class="system-progress-icon">
                    <span class="material-symbols-outlined" style="font-size:20px;">memory</span>
                </div>
                <div class="system-progress-line"></div>
                <div class="system-progress-text">Initiating Multi-Agent Workflow</div>
            </div>
            """, unsafe_allow_html=True)

            # 3. AI Generated Synthesis Card
            if "writer" in res:
                st.markdown("""
                <div class="system-response-row">
                    <div class="system-avatar-badge">
                        <span class="material-symbols-outlined" style="font-size:20px;">science</span>
                    </div>
                    
                """, unsafe_allow_html=True)
                
                st.markdown(res["writer"])
                
                # Inline Citations Widget from research
                sources_found = extract_sources_from_text(res.get("search", ""), res.get("writer", ""))
                if sources_found:
                    for s_item in sources_found[:2]:
                        st.markdown(f"""
                        <div class="inline-citation">
                            <span class="material-symbols-outlined citation-icon">article</span>
                            <div>
                                <div class="citation-title">{s_item.get('title', 'Academic Reference')}</div>
                                <div class="citation-sub">{s_item.get('domain', '')} • Referenced by Reader Agent • <a href="{s_item.get('url','#')}" target="_blank" style="color:var(--secondary);text-decoration:none;">View ↗</a></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                
                st.markdown("</div></div>", unsafe_allow_html=True)

            # 4. Peer Review Critic Feedback
            if "critic" in res:
                st.markdown("""
                <div class="system-response-row" style="margin-top:1rem;">
                    <div class="system-avatar-badge" style="border-color:var(--secondary);color:var(--secondary);">
                        <span class="material-symbols-outlined" style="font-size:20px;">fact_check</span>
                    </div>
                    <div class="system-response-card" style="border-left:3px solid var(--secondary);">
                        <div style="font-size:0.75rem;font-weight:600;color:var(--secondary);letter-spacing:0.1em;text-transform:uppercase;margin-bottom:0.6rem;">
                            ⚖️ Peer Review & Audit Evaluation
                        </div>
                """, unsafe_allow_html=True)
                st.markdown(res["critic"])
                st.markdown("</div></div>", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # Bottom Input Dock (Stitch Floating Bar)
        # st.markdown('<div class="bottom-dock-container">', unsafe_allow_html=True)
        
        # Starter topic chips above input
        st.markdown("<div style='font-size:0.75rem;color:var(--on-surface-variant);margin-bottom:0.4rem;font-weight:500;'>SUGGESTED TOPICS:</div>", unsafe_allow_html=True)
        starter_chips = [
            "Quantum Entanglement in NISQ",
            "LLM Multi-Agent Orchestration",
            "Solid-State Battery Electrolytes",
            "CRISPR Epigenome Editing"
        ]
        sc_cols = st.columns(len(starter_chips))
        for idx, chip in enumerate(starter_chips):
            with sc_cols[idx]:
                if st.button(chip, key=f"chip_btn_{idx}", use_container_width=True):
                    st.session_state.topic_input = chip
                    st.session_state.active_topic = chip
                    st.session_state.results = {}
                    st.session_state.step_times = {}
                    st.session_state.running = True
                    st.session_state.done = False
                    st.rerun()

        # Input box + Send action
        input_c1, input_c2 = st.columns([5, 1])
        with input_c1:
            chat_input_val = st.text_input(
                "Research prompt input",
                value=st.session_state.topic_input,
                placeholder="Refine analysis or ask follow-up query...",
                key="main_search_query_input",
                label_visibility="collapsed"
            )
        with input_c2:
            send_btn = st.button("🚀 Send", use_container_width=True)

        st.markdown("""
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:0.4rem; font-size:0.72rem; color:var(--on-surface-variant);">
            <span>Press Send to execute autonomous 4-agent synthesis</span>
            <span style="color:var(--secondary);">⚙️ Multi-Agent Swarm Active</span>
        </div>
        </div>
        """, unsafe_allow_html=True)

        # Trigger Handler
        if send_btn:
            val_clean = chat_input_val.strip()
            if not val_clean:
                st.warning("Please enter a research topic first.")
            else:
                st.session_state.topic_input = val_clean
                st.session_state.active_topic = val_clean
                st.session_state.results = {}
                st.session_state.step_times = {}
                st.session_state.running = True
                st.session_state.done = False
                st.rerun()

        # Pipeline Execution Engine
        if st.session_state.running and not st.session_state.done:
            topic_str = st.session_state.active_topic or st.session_state.topic_input
            custom_llm = get_llm(model_choice, temperature=temperature)
            exec_res = {}
            exec_t = {}
            t_start_all = time.time()

            # 1. Search Agent
            t1 = time.time()
            with st.spinner("🔍 Search Agent retrieving recent authoritative web sources..."):
                try:
                    s_agent = build_search_agent(custom_llm=custom_llm)
                    sr = s_agent.invoke({
                        "messages": [("user", f"Find recent, reliable and detailed technical information about: {topic_str}")]
                    })
                    exec_res["search"] = extract_text(sr["messages"][-1].content)
                except Exception as e:
                    exec_res["search"] = f"Search error: {str(e)}"
            exec_t["search"] = time.time() - t1
            st.session_state.results = dict(exec_res)
            st.session_state.step_times = dict(exec_t)

            # 2. Reader Agent
            t2 = time.time()
            with st.spinner("📄 Reader Agent scraping top primary technical resources..."):
                try:
                    r_agent = build_reader_agent(custom_llm=custom_llm)
                    rr = r_agent.invoke({
                        "messages": [("user",
                            f"Based on the following search results about '{topic_str}', "
                            f"pick the most relevant URL and scrape it for deeper content.\n\n"
                            f"Search Results:\n{exec_res['search'][:800]}"
                        )]
                    })
                    exec_res["reader"] = extract_text(rr["messages"][-1].content)
                except Exception as e:
                    exec_res["reader"] = f"Reader error: {str(e)}"
            exec_t["reader"] = time.time() - t2
            st.session_state.results = dict(exec_res)
            st.session_state.step_times = dict(exec_t)

            # 3. Writer Chain
            t3 = time.time()
            with st.spinner("✍️ Writer Chain drafting structured intelligence synthesis..."):
                combined_text = (
                    f"SEARCH RESULTS:\n{exec_res['search']}\n\n"
                    f"DETAILED SCRAPED CONTENT:\n{exec_res['reader']}"
                )
                try:
                    w_chain = writer_prompt | custom_llm | StrOutputParser()
                    raw_w = w_chain.invoke({
                        "topic": topic_str,
                        "research": combined_text
                    })
                    exec_res["writer"] = extract_text(raw_w)
                except Exception as e:
                    exec_res["writer"] = f"Writer error: {str(e)}"
            exec_t["writer"] = time.time() - t3
            st.session_state.results = dict(exec_res)
            st.session_state.step_times = dict(exec_t)

            # 4. Critic Chain
            t4 = time.time()
            with st.spinner("🧐 Critic Chain evaluating factual depth & scoring..."):
                try:
                    c_chain = critic_prompt | custom_llm | StrOutputParser()
                    raw_c = c_chain.invoke({
                        "report": exec_res["writer"]
                    })
                    exec_res["critic"] = extract_text(raw_c)
                except Exception as e:
                    exec_res["critic"] = f"Critic error: {str(e)}"
            exec_t["critic"] = time.time() - t4
            exec_t["total"] = time.time() - t_start_all

            # Archive in History (Screen 2)
            c_meta = parse_critic_feedback(exec_res.get("critic", ""))
            st.session_state.history.append({
                "topic": topic_str,
                "timestamp": datetime.now().strftime("%H:%M"),
                "date_label": "Today",
                "results": exec_res,
                "step_times": exec_t,
                "critic_data": c_meta,
                "model": model_choice
            })

            st.session_state.results = exec_res
            st.session_state.step_times = exec_t
            st.session_state.running = False
            st.session_state.done = True
            st.rerun()

    # Right Rail: Agent Workflow (Stitch Screen 1 Right Panel)
    with rail_col:
        st.markdown("""
        <div class="workflow-rail">
            <div class="workflow-rail-header">
                <div class="workflow-rail-title">
                    <span class="material-symbols-outlined" style="color:var(--primary);font-size:20px;">lan</span>
                    <span>Agent Workflow</span>
                </div>
                <div class="workflow-rail-sub">Monitoring active synthesis chains.</div>
            </div>
            <div class="workflow-rail-body">
        """, unsafe_allow_html=True)

        def node_status(key):
            if not res:
                return "waiting", "schedule", "var(--outline)"
            if key in res:
                return "done", "check", "var(--success)"
            if st.session_state.running:
                return "active", "sync", "var(--secondary)"
            return "waiting", "schedule", "var(--outline)"

        # 1. Search Agent
        st_s, icon_s, col_s = node_status("search")
        t_s = times.get("search", 0.0)
        st.markdown(f"""
        <div class="agent-node-card {st_s}">
            <div class="node-top-row">
                <div class="node-left-group">
                    <div class="node-icon-circle">
                        <span class="material-symbols-outlined" style="font-size:16px;">search</span>
                    </div>
                    <span class="node-title">Search Agent</span>
                </div>
                <div style="display:flex;align-items:center;gap:0.4rem;">
                    <span class="node-timer-tag {st_s}">⏱ {t_s:.1f}s</span>
                    <span class="material-symbols-outlined" style="font-size:16px;color:{col_s};">{icon_s}</span>
                </div>
            </div>
            <div class="node-desc">Retrieved web sources & verified citations</div>
            <div class="node-chip-row">
                <span class="node-source-chip">arXiv.org</span>
                <span class="node-source-chip">Nature Phys.</span>
                <span class="node-source-chip">IEEE</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # 2. Reader Agent
        st_r, icon_r, col_r = node_status("reader")
        t_r = times.get("reader", 0.0)
        st.markdown(f"""
        <div class="agent-node-card {st_r}">
            <div class="node-top-row">
                <div class="node-left-group">
                    <div class="node-icon-circle" style="color:var(--primary);">
                        <span class="material-symbols-outlined" style="font-size:16px;">menu_book</span>
                    </div>
                    <span class="node-title" style="color:var(--primary);">Reader Agent</span>
                </div>
                <div style="display:flex;align-items:center;gap:0.4rem;">
                    <span class="node-timer-tag {st_r}">⏱ {t_r:.1f}s</span>
                    <span class="material-symbols-outlined" style="font-size:16px;color:{col_r};">{icon_r}</span>
                </div>
            </div>
            <div class="node-desc">Deep technical HTML parsing & content extraction</div>
        </div>
        """, unsafe_allow_html=True)

        # 3. Writer Chain
        st_w, icon_w, col_w = node_status("writer")
        t_w = times.get("writer", 0.0)
        st.markdown(f"""
        <div class="agent-node-card {st_w}">
            <div class="node-top-row">
                <div class="node-left-group">
                    <div class="node-icon-circle" style="color:var(--primary);">
                        <span class="material-symbols-outlined" style="font-size:16px;">edit_document</span>
                    </div>
                    <span class="node-title">Writer Chain</span>
                </div>
                <div style="display:flex;align-items:center;gap:0.4rem;">
                    <span class="node-timer-tag {st_w}">⏱ {t_w:.1f}s</span>
                    <span class="material-symbols-outlined" style="font-size:16px;color:{col_w};">{icon_w}</span>
                </div>
            </div>
            <div class="node-desc">Drafting structured intelligence report</div>
        </div>
        """, unsafe_allow_html=True)

        # 4. Critic Chain
        st_c, icon_c, col_c = node_status("critic")
        t_c = times.get("critic", 0.0)
        st.markdown(f"""
        <div class="agent-node-card {st_c}">
            <div class="node-top-row">
                <div class="node-left-group">
                    <div class="node-icon-circle">
                        <span class="material-symbols-outlined" style="font-size:16px;">fact_check</span>
                    </div>
                    <span class="node-title">Critic Chain</span>
                </div>
                <div style="display:flex;align-items:center;gap:0.4rem;">
                    <span class="node-timer-tag {st_c}">⏱ {t_c:.1f}s</span>
                    <span class="material-symbols-outlined" style="font-size:16px;color:{col_c};">{icon_c}</span>
                </div>
            </div>
            <div class="node-desc">Evaluating factual integrity & audit scoring</div>
        </div>
        </div>
        </div>
        """, unsafe_allow_html=True)

        # Actions at bottom of workflow
        if res:
            st.markdown("<div style='margin-top:0.8rem;'></div>", unsafe_allow_html=True)
            if "writer" in res:
                st.download_button(
                    label="⬇  Export Markdown (.md)",
                    data=res["writer"],
                    file_name=f"Synthetica_Research_{int(time.time())}.md",
                    mime="text/markdown",
                    use_container_width=True
                )
            if st.button("🔄 Reset Workflow", use_container_width=True):
                st.session_state.results = {}
                st.session_state.step_times = {}
                st.session_state.running = False
                st.session_state.done = False
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# ── VIEW 2: RESEARCH HISTORY (Stitch Screen 2 Exact Timeline) ────────────────
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.active_nav == "History":
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <div style="font-size:0.75rem;font-weight:600;color:var(--secondary);letter-spacing:0.15em;text-transform:uppercase;margin-bottom:0.4rem;">SESSION LOG</div>
        <h1 style="font-size:2rem;font-weight:600;color:var(--on-surface);margin:0 0 0.5rem;">Research History</h1>
        <p style="font-size:1rem;color:var(--on-surface-variant);margin:0;max-width:650px;">
            A chronological record of executed queries, involved agents, and finalized outputs.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.history:
        st.markdown('<div class="history-view-container"><div class="history-timeline-spine"></div>', unsafe_allow_html=True)
        
        for idx, entry in enumerate(reversed(st.session_state.history)):
            h_time = entry.get('step_times', {}).get('total', 0.0)
            h_score = entry.get('critic_data', {}).get('score', 'Evaluated')
            
            st.markdown(f"""
            <div class="history-timeline-node">
                <div class="history-node-bullet"></div>
                <div class="history-date-label">
                    <div style="font-size:0.75rem;font-weight:600;color:var(--on-surface-variant);">{entry.get('date_label', 'Today')}</div>
                    <div style="font-family:'JetBrains Mono',monospace;font-size:0.68rem;color:var(--outline);">{entry.get('timestamp', '')}</div>
                </div>
                <div class="history-card-box">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:0.8rem;">
                        <div class="history-card-title">{entry['topic']}</div>
                        <span class="history-status-tag">Completed</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:1rem;">
                        <div style="display:flex;gap:0.5rem;flex-wrap:wrap;">
                            <span style="background:var(--bg-surface);padding:0.3rem 0.7rem;border-radius:8px;font-size:0.78rem;color:var(--secondary);display:flex;align-items:center;gap:0.3rem;">
                                <span class="material-symbols-outlined" style="font-size:14px;">memory</span> Data Architect
                            </span>
                            <span style="background:var(--bg-surface);padding:0.3rem 0.7rem;border-radius:8px;font-size:0.78rem;color:var(--primary);display:flex;align-items:center;gap:0.3rem;">
                                <span class="material-symbols-outlined" style="font-size:14px;">library_books</span> Scholar Agent
                            </span>
                            <span style="background:var(--bg-surface);padding:0.3rem 0.7rem;border-radius:8px;font-size:0.78rem;color:var(--success);display:flex;align-items:center;gap:0.3rem;">
                                <span class="material-symbols-outlined" style="font-size:14px;">fact_check</span> Critic ({h_score})
                            </span>
                        </div>
                        <div style="font-family:'JetBrains Mono',monospace;font-size:0.85rem;color:var(--on-surface-variant);">
                            Execution Time: <strong style="color:var(--on-surface);">{h_time:.1f}s</strong>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            c_h1, c_h2 = st.columns([1, 4])
            with c_h1:
                if st.button(f"Load Session #{len(st.session_state.history) - idx}", key=f"btn_h_load_{idx}", use_container_width=True):
                    st.session_state.results = entry["results"]
                    st.session_state.step_times = entry["step_times"]
                    st.session_state.active_topic = entry["topic"]
                    st.session_state.done = True
                    st.session_state.running = False
                    st.session_state.active_nav = "Research"
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
        
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.results = {}
            st.session_state.step_times = {}
            st.session_state.done = False
            st.rerun()
    else:
        st.markdown("""
        <div style="background:var(--surface-container);border:1px solid var(--surface-container-highest);border-radius:16px;padding:3rem;text-align:center;color:var(--on-surface-variant);margin-top:2rem;">
            <span class="material-symbols-outlined" style="font-size:40px;color:var(--tertiary);margin-bottom:0.8rem;">history</span>
            <p style="font-size:1rem;margin:0;">No research sessions recorded yet. Launch a synthesis query from Research Chat to generate your timeline.</p>
        </div>
        """, unsafe_allow_html=True)