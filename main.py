import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

import streamlit as st
from news_fetcher import fetch_news
from vector_store import build_vector_store
from rag_pipeline import ask

st.set_page_config(page_title="NewsRAG", page_icon="&#9889;", layout="wide", initial_sidebar_state="expanded")

for k, v in {
    "dark_mode": True, "article_count": 0, "indexed_topic": "",
    "chat_history": [], "ready": False
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── CSS (uses triple-double-quotes, no HTML inside so no conflict) ────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html,body,[data-testid="stAppViewContainer"],[data-testid="stAppViewContainer"]>div{
    background:#07071a!important;font-family:Inter,sans-serif!important;color:#e0e0f0!important}
#MainMenu,footer,header,[data-testid="stToolbar"]{display:none!important}
[data-testid="InputInstructions"]{display:none!important}
.block-container{padding:0!important;max-width:100%!important}

[data-testid="stSidebar"]{background:rgba(10,10,30,0.97)!important;border-right:1px solid rgba(99,102,241,0.15)!important;min-width:270px!important;max-width:270px!important}
[data-testid="stSidebar"]>div{background:transparent!important;padding:0!important}
section[data-testid="stSidebar"]>div>div>div{padding:1.4rem 1.2rem!important;display:flex!important;flex-direction:column!important;min-height:100vh!important;gap:0!important}
[data-testid="stSidebar"],[data-testid="stSidebar"] p,[data-testid="stSidebar"] span,[data-testid="stSidebar"] div,[data-testid="stSidebar"] label{color:#c8c8e8!important}

[data-testid="stSidebar"] .stTextInput input{background:#0d0d25!important;border:1.5px solid rgba(99,102,241,0.25)!important;border-radius:8px!important;color:#e0e0f0!important;-webkit-text-fill-color:#e0e0f0!important;font-family:Inter,sans-serif!important;font-size:0.88rem!important;padding:0.65rem 0.9rem!important;transition:border-color 0.2s,box-shadow 0.2s!important}
[data-testid="stSidebar"] .stTextInput input:focus{border-color:#6366f1!important;box-shadow:0 0 0 3px rgba(99,102,241,0.15)!important}
[data-testid="stSidebar"] .stTextInput input::placeholder{color:#4a4a7a!important;-webkit-text-fill-color:#4a4a7a!important;opacity:1!important;font-style:italic!important}
[data-testid="stSidebar"] .stTextInput label{display:none!important}

[data-testid="stSidebar"] [data-baseweb="select"]>div{background:#0a0a20!important;border:1.5px solid rgba(99,102,241,0.25)!important;border-radius:8px!important;color:#ffffff!important;font-family:Inter,sans-serif!important;font-size:0.88rem!important;min-height:40px!important}
[data-testid="stSidebar"] [data-baseweb="select"] span{color:#e0e0f0!important}
[data-testid="stSidebar"] [data-baseweb="select"] svg{fill:#4a4a6a!important}
[data-baseweb="popover"]{background:#0d0d28!important;border:1px solid rgba(99,102,241,0.2)!important;border-radius:10px!important;overflow:hidden!important;box-shadow:0 20px 60px rgba(0,0,0,0.7)!important}
[data-baseweb="menu"]{background:#0d0d28!important}
[role="option"]{color:#c8c8e8!important;background:#0d0d28!important;font-family:Inter,sans-serif!important;font-size:0.87rem!important;padding:10px 14px!important}
[role="option"]:hover,[aria-selected="true"]{background:rgba(99,102,241,0.15)!important;color:#a5b4fc!important}

[data-testid="stSidebar"] .stSlider [role="slider"]{background:#6366f1!important;border-color:#6366f1!important}
[data-testid="stSidebar"] .stSlider [class*="track-active"]{background:#6366f1!important}
[data-testid="stSidebar"] .stSlider label{color:#4a4a6a!important;font-size:0.68rem!important;font-weight:600!important;letter-spacing:0.1em!important;text-transform:uppercase!important}

[data-testid="stSidebar"] .stButton>button{background:linear-gradient(135deg,#6366f1,#a855f7)!important;color:#fff!important;border:none!important;border-radius:10px!important;font-family:Inter,sans-serif!important;font-weight:600!important;font-size:0.88rem!important;padding:0.72rem 1rem!important;width:100%!important;box-shadow:0 4px 20px rgba(99,102,241,0.3)!important;transition:transform 0.18s,box-shadow 0.18s!important;cursor:pointer!important}
[data-testid="stSidebar"] .stButton>button:hover{transform:translateY(-2px)!important;box-shadow:0 8px 32px rgba(99,102,241,0.4)!important}

.stTextInput input{background:#0d0d22!important;border:1.5px solid rgba(99,102,241,0.25)!important;border-radius:12px!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;caret-color:#6366f1!important;font-family:Inter,sans-serif!important;font-size:1rem!important;padding:0.9rem 1.2rem!important;transition:all 0.2s!important}
.stTextInput input:focus{border-color:#6366f1!important;box-shadow:0 0 0 3px rgba(99,102,241,0.15)!important;background:rgba(99,102,241,0.05)!important}
.stTextInput input::placeholder{color:#4a4a7a!important;-webkit-text-fill-color:#4a4a7a!important;font-style:italic!important}
.stTextInput input:disabled{opacity:0.3!important}
.stTextInput label{display:none!important}

.ask-btn .stButton>button{background:linear-gradient(135deg,#6366f1,#a855f7)!important;color:#fff!important;border:none!important;border-radius:12px!important;font-family:Inter,sans-serif!important;font-weight:600!important;font-size:0.92rem!important;padding:0.9rem 1rem!important;width:100%!important;box-shadow:0 4px 20px rgba(99,102,241,0.3)!important;transition:transform 0.18s,box-shadow 0.18s!important}
.ask-btn .stButton>button:hover{transform:translateY(-2px)!important;box-shadow:0 8px 32px rgba(99,102,241,0.45)!important}
.ask-btn .stButton>button:disabled{background:rgba(255,255,255,0.06)!important;box-shadow:none!important;transform:none!important;color:#2e2e4e!important}

.ghost-btn .stButton>button{background:rgba(255,255,255,0.03)!important;border:1px solid rgba(99,102,241,0.15)!important;color:#6060a0!important;box-shadow:none!important;font-size:0.8rem!important;padding:0.55rem 0.9rem!important;border-radius:8px!important;font-weight:500!important;transition:all 0.2s!important}
.ghost-btn .stButton>button:hover{border-color:#6366f1!important;color:#a5b4fc!important;background:rgba(99,102,241,0.08)!important;transform:none!important;box-shadow:none!important}

.danger-btn .stButton>button{background:transparent!important;border:1px solid rgba(239,68,68,0.2)!important;color:#f87171!important;box-shadow:none!important;font-size:0.78rem!important;padding:0.5rem 0.9rem!important;border-radius:8px!important;transition:all 0.2s!important}
.danger-btn .stButton>button:hover{background:rgba(239,68,68,0.08)!important;transform:none!important;box-shadow:none!important}

.theme-btn .stButton>button{background:rgba(255,255,255,0.04)!important;border:1px solid rgba(99,102,241,0.15)!important;color:#6060a0!important;box-shadow:none!important;font-size:0.78rem!important;padding:0.45rem 0.9rem!important;border-radius:100px!important;width:auto!important;transition:all 0.2s!important}
.theme-btn .stButton>button:hover{border-color:#6366f1!important;color:#a5b4fc!important;background:rgba(99,102,241,0.08)!important;transform:none!important;box-shadow:none!important}

.stSuccess>div{background:rgba(99,102,241,0.08)!important;border-color:rgba(99,102,241,0.25)!important;border-radius:10px!important;color:#a5b4fc!important}
.stError>div,.stWarning>div{border-radius:10px!important}
.stSpinner>div{border-top-color:#6366f1!important}
::-webkit-scrollbar{width:4px}
::-webkit-scrollbar-thumb{background:rgba(99,102,241,0.2);border-radius:2px}

@keyframes ticker{0%{transform:translateX(0)}100%{transform:translateX(-50%)}}
.ticker-wrap{overflow:hidden;white-space:nowrap;border-top:1px solid rgba(99,102,241,0.1);padding:6px 0;margin-top:1rem;background:rgba(99,102,241,0.03)}
.ticker-inner{display:inline-block;animation:ticker 32s linear infinite;font-size:0.72rem;color:#2e2e4e;font-family:monospace;letter-spacing:0.04em}
.ticker-inner span{margin:0 2rem}
.ticker-inner span b{color:#6366f1}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ── All HTML blocks stored as plain variables (no f-strings, no quote issues) ─

SIDEBAR_BRAND = (
    '<div style="display:flex;align-items:center;gap:10px;margin-bottom:1.2rem;'
    'background:rgba(99,102,241,0.08);border:0.5px solid rgba(99,102,241,0.2);'
    'border-radius:12px;padding:12px">'
    '<div style="width:32px;height:32px;border-radius:8px;flex-shrink:0;'
    'background:linear-gradient(135deg,#6366f1,#a855f7);'
    'display:flex;align-items:center;justify-content:center;font-size:1rem">&#9889;</div>'
    '<div>'
    '<div style="font-size:0.95rem;font-weight:700;color:#fff;line-height:1.1">NewsRAG</div>'
    '<div style="font-size:0.6rem;color:#4a4a6a;letter-spacing:0.08em;text-transform:uppercase">AI News Intelligence</div>'
    '</div></div>'
)

SB_DIVIDER = '<div style="height:1px;background:rgba(99,102,241,0.1);margin:0.8rem 0"></div>'

HERO_HTML = (
    '<div style="text-align:center;margin-bottom:2rem;position:relative">'
    '<div style="position:absolute;top:-40px;left:50%;transform:translateX(-50%);'
    'width:400px;height:400px;border-radius:50%;'
    'background:radial-gradient(circle,rgba(99,102,241,0.06) 0%,transparent 70%);'
    'pointer-events:none"></div>'
    '<div style="position:relative;z-index:1">'

    '<div style="display:inline-flex;align-items:center;gap:8px;'
    'background:rgba(99,102,241,0.08);border:0.5px solid rgba(99,102,241,0.25);'
    'border-radius:100px;padding:5px 16px;margin-bottom:1.4rem;'
    'font-size:0.68rem;font-weight:600;letter-spacing:0.1em;'
    'text-transform:uppercase;color:#a5b4fc">'
    '<span style="width:6px;height:6px;border-radius:50%;background:#6366f1;'
    'display:inline-block;box-shadow:0 0 8px #6366f1"></span>'
    '&nbsp;Live &middot; RAG-Powered &middot; Cited Sources'
    '</div>'

    '<div style="font-weight:800;font-size:clamp(2.4rem,5vw,3.8rem);'
    'line-height:1.06;letter-spacing:-0.03em;color:#e0e0f0;margin-bottom:0.8rem">'
    'Ask the News.<br>'
    '<span style="background:linear-gradient(135deg,#a5b4fc,#e879f9);'
    '-webkit-background-clip:text;-webkit-text-fill-color:transparent;'
    'background-clip:text">Get Real Answers.</span>'
    '</div>'

    '<div style="font-size:0.92rem;color:#3a3a5a;max-width:440px;'
    'margin:0 auto 1.8rem;line-height:1.7;font-weight:400">'
    'Fetch articles from world-class publications, '
    'then interrogate them with AI &mdash; every answer cites its source.'
    '</div>'

    '<div style="display:flex;justify-content:center;gap:1.5rem;flex-wrap:wrap">'

    '<div style="text-align:center">'
    '<div style="font-size:1.3rem;font-weight:700;color:#a5b4fc;font-family:monospace">RAG</div>'
    '<div style="font-size:0.65rem;color:#2e2e4e;text-transform:uppercase;letter-spacing:0.08em;margin-top:2px">Technology</div>'
    '</div>'

    '<div style="width:1px;background:rgba(99,102,241,0.15)"></div>'

    '<div style="text-align:center">'
    '<div style="font-size:1.3rem;font-weight:700;color:#c084fc;font-family:monospace">10+</div>'
    '<div style="font-size:0.65rem;color:#2e2e4e;text-transform:uppercase;letter-spacing:0.08em;margin-top:2px">Sources</div>'
    '</div>'

    '<div style="width:1px;background:rgba(99,102,241,0.15)"></div>'

    '<div style="text-align:center">'
    '<div style="font-size:1.3rem;font-weight:700;color:#818cf8;font-family:monospace">8</div>'
    '<div style="font-size:0.65rem;color:#2e2e4e;text-transform:uppercase;letter-spacing:0.08em;margin-top:2px">Countries</div>'
    '</div>'

    '</div>'  # flex row
    '</div>'  # z-index
    '</div>'  # outer
)

STEPS_HTML = (
    '<div style="display:flex;justify-content:center;gap:0.8rem;flex-wrap:wrap;margin-bottom:1.8rem">'

    '<div style="background:rgba(99,102,241,0.06);border:0.5px solid rgba(99,102,241,0.15);'
    'border-radius:10px;padding:0.7rem 1.1rem;font-size:0.82rem;color:#6060a0;'
    'display:flex;align-items:center;gap:8px">'
    '<span style="font-family:monospace;color:#6366f1;font-weight:700;font-size:0.9rem">01</span>'
    ' Enter topic in sidebar'
    '</div>'

    '<div style="background:rgba(99,102,241,0.06);border:0.5px solid rgba(99,102,241,0.15);'
    'border-radius:10px;padding:0.7rem 1.1rem;font-size:0.82rem;color:#6060a0;'
    'display:flex;align-items:center;gap:8px">'
    '<span style="font-family:monospace;color:#6366f1;font-weight:700;font-size:0.9rem">02</span>'
    ' Fetch &amp; Index News'
    '</div>'

    '<div style="background:rgba(99,102,241,0.06);border:0.5px solid rgba(99,102,241,0.15);'
    'border-radius:10px;padding:0.7rem 1.1rem;font-size:0.82rem;color:#6060a0;'
    'display:flex;align-items:center;gap:8px">'
    '<span style="font-family:monospace;color:#6366f1;font-weight:700;font-size:0.9rem">03</span>'
    ' Ask below &darr;'
    '</div>'

    '</div>'
)

ASK_BAR_READY = (
    '<div style="background:rgba(99,102,241,0.05);border:0.5px solid rgba(99,102,241,0.15);'
    'border-radius:14px 14px 0 0;padding:0.65rem 1.2rem 0.5rem;'
    'display:flex;align-items:center;gap:6px">'
    '<span style="width:6px;height:6px;border-radius:50%;background:#22c55e;'
    'display:inline-block;box-shadow:0 0 6px #22c55e"></span>'
    '<span style="color:#22c55e;font-size:0.68rem;font-weight:600;'
    'font-family:monospace;letter-spacing:0.06em">Ready &mdash; ask anything</span>'
    '</div>'
)

ASK_BAR_WAIT = (
    '<div style="background:rgba(99,102,241,0.03);border:0.5px solid rgba(99,102,241,0.08);'
    'border-radius:14px 14px 0 0;padding:0.65rem 1.2rem 0.5rem;'
    'display:flex;align-items:center;gap:6px">'
    '<span style="color:#2e2e4e;font-size:0.68rem;font-family:monospace">'
    '&#9675; Fetch news first from the sidebar'
    '</span>'
    '</div>'
)

TICKER_HTML = (
    '<div class="ticker-wrap"><div class="ticker-inner">'
    '<span>&#9889; <b>RAG:</b> Retrieval-Augmented Generation</span>'
    '<span>&#127470;&#127475; <b>India:</b> TOI &middot; Hindu &middot; NDTV</span>'
    '<span>&#127482;&#127480; <b>USA:</b> NYT &middot; CNN &middot; Bloomberg</span>'
    '<span>&#127468;&#127463; <b>UK:</b> BBC &middot; Guardian &middot; Telegraph</span>'
    '<span>&#127462;&#127482; <b>Australia:</b> ABC &middot; SMH</span>'
    '<span>&#128225; <b>Live:</b> Fetch fresh articles anytime</span>'
    '<span>&#9889; <b>RAG:</b> Retrieval-Augmented Generation</span>'
    '<span>&#127470;&#127475; <b>India:</b> TOI &middot; Hindu &middot; NDTV</span>'
    '<span>&#127482;&#127480; <b>USA:</b> NYT &middot; CNN &middot; Bloomberg</span>'
    '<span>&#127468;&#127463; <b>UK:</b> BBC &middot; Guardian &middot; Telegraph</span>'
    '</div></div>'
)

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="theme-btn">', unsafe_allow_html=True)
    if st.button("&#9728; Light" if st.session_state.dark_mode else "&#9790; Dark", key="tog"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    st.markdown(SIDEBAR_BRAND, unsafe_allow_html=True)

    # Topic
    st.markdown(
        '<div style="font-size:0.62rem;font-weight:600;letter-spacing:0.14em;'
        'text-transform:uppercase;color:#4a4a6a;margin-bottom:0.4rem;'
        'font-family:monospace">&#128269; Topic</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div style="background:rgba(99,102,241,0.06);border:0.5px solid rgba(99,102,241,0.15);'
        'border-radius:10px;padding:10px;margin-bottom:0.7rem">',
        unsafe_allow_html=True
    )
    topic = st.text_input("t", placeholder="e.g. India petrol prices...", key="sb_topic")
    st.markdown('</div>', unsafe_allow_html=True)

    # Country
    st.markdown(
        '<div style="font-size:0.62rem;font-weight:600;letter-spacing:0.14em;'
        'text-transform:uppercase;color:#4a4a6a;margin-bottom:0.4rem;'
        'font-family:monospace">&#127758; Country Edition</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div style="background:rgba(99,102,241,0.06);border:0.5px solid rgba(99,102,241,0.15);'
        'border-radius:10px;padding:10px;margin-bottom:0.7rem">',
        unsafe_allow_html=True
    )
    country_opts = [
        ("🌍  All Countries", ""),
        ("🇮🇳  India",        "in"),
        ("🇺🇸  USA",          "us"),
        ("🇬🇧  UK",           "gb"),
        ("🇦🇺  Australia",    "au"),
        ("🇨🇦  Canada",       "ca"),
        ("🇩🇪  Germany",      "de"),
        ("🇸🇬  Singapore",    "sg"),
    ]
    idx = st.selectbox("cy", range(len(country_opts)),
                       format_func=lambda i: country_opts[i][0],
                       label_visibility="collapsed")
    country = country_opts[idx][1]
    country_name = country_opts[idx][0]
    st.markdown('</div>', unsafe_allow_html=True)

    # Articles slider
    st.markdown(
        '<div style="font-size:0.62rem;font-weight:600;letter-spacing:0.14em;'
        'text-transform:uppercase;color:#4a4a6a;margin-bottom:0.4rem;'
        'font-family:monospace">&#128196; Articles</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div style="background:rgba(99,102,241,0.06);border:0.5px solid rgba(99,102,241,0.15);'
        'border-radius:10px;padding:10px;margin-bottom:0.7rem">',
        unsafe_allow_html=True
    )
    num = st.slider("n", 5, 30, 15, 5, label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)

    if st.button("&#9889;  Fetch & Index News", use_container_width=True):
        if not topic.strip():
            st.error("Enter a topic first!")
        else:
            with st.spinner(f"Fetching..."):
                try:
                    arts = fetch_news(query=topic, page_size=num, country=country)
                    if not arts:
                        st.warning("No articles found. Try different keywords.")
                    else:
                        build_vector_store(arts)
                        st.session_state.article_count += len(arts)
                        st.session_state.indexed_topic  = topic
                        st.session_state.ready          = True
                        st.success(f"Done! {len(arts)} articles indexed.")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    st.markdown(SB_DIVIDER, unsafe_allow_html=True)

    if st.session_state.ready:
        art_count = st.session_state.article_count
        itopic    = st.session_state.indexed_topic
        st.markdown(
            '<div style="background:rgba(34,197,94,0.06);border:0.5px solid rgba(34,197,94,0.2);'
            'border-radius:10px;padding:10px 12px;margin-bottom:8px">'
            '<div style="display:flex;align-items:center;gap:6px;margin-bottom:4px">'
            '<span style="width:6px;height:6px;border-radius:50%;background:#22c55e;'
            'display:inline-block;box-shadow:0 0 6px #22c55e"></span>'
            '<span style="font-size:0.6rem;font-weight:700;letter-spacing:0.1em;'
            'text-transform:uppercase;color:#22c55e;font-family:monospace">Live &amp; Ready</span>'
            '</div>'
            f'<div style="font-size:0.85rem;color:#e0e0f0;font-weight:600;margin-bottom:2px">{itopic}</div>'
            f'<div style="font-size:0.7rem;color:#4a4a6a;font-family:monospace">{art_count} articles indexed</div>'
            '</div>',
            unsafe_allow_html=True
        )
        st.markdown('<div class="ghost-btn">', unsafe_allow_html=True)
        if st.button("&#128260; Fetch More (same topic)", use_container_width=True):
            with st.spinner("Fetching more..."):
                try:
                    arts = fetch_news(query=st.session_state.indexed_topic, page_size=15, country=country)
                    build_vector_store(arts)
                    st.session_state.article_count += len(arts)
                    st.success(f"Added {len(arts)} more!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="flex:1;min-height:1.5rem"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="border-top:0.5px solid rgba(99,102,241,0.1);padding-top:10px;'
        'font-family:monospace;font-size:0.6rem;color:#2e2e4e;'
        'letter-spacing:0.06em;text-align:center;margin-bottom:8px">'
        'LangChain &middot; ChromaDB &middot; Groq &middot; NewsAPI'
        '</div>',
        unsafe_allow_html=True
    )
    if st.session_state.chat_history:
        st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
        if st.button("&#128465; Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# ── MAIN ──────────────────────────────────────────────────────────────────────
_, mid, _ = st.columns([1, 6, 1])

with mid:
    st.markdown('<div style="height:2.5rem"></div>', unsafe_allow_html=True)

    if not st.session_state.chat_history:
        st.markdown(HERO_HTML, unsafe_allow_html=True)
        if not st.session_state.ready:
            st.markdown(STEPS_HTML, unsafe_allow_html=True)

    # Chat history
    for entry in st.session_state.chat_history:
        # User bubble
        st.markdown(
            '<div style="display:flex;justify-content:flex-end;margin-bottom:0.8rem">'
            '<div style="background:linear-gradient(135deg,rgba(99,102,241,0.25),rgba(168,85,247,0.25));'
            'border:0.5px solid rgba(99,102,241,0.3);border-radius:18px 18px 4px 18px;'
            'padding:0.8rem 1.2rem;max-width:72%;font-size:0.92rem;'
            'color:#e0e0f0;line-height:1.6">'
            + entry['question'] +
            '</div></div>',
            unsafe_allow_html=True
        )

        # AI bubble
        st.markdown(
            '<div style="display:flex;align-items:flex-start;gap:10px;margin-bottom:0.6rem">'
            '<div style="width:28px;height:28px;border-radius:50%;flex-shrink:0;margin-top:3px;'
            'background:linear-gradient(135deg,#6366f1,#a855f7);'
            'display:flex;align-items:center;justify-content:center;font-size:0.8rem;'
            'box-shadow:0 2px 12px rgba(99,102,241,0.4)">&#9889;</div>'
            '<div style="background:rgba(99,102,241,0.06);border:0.5px solid rgba(99,102,241,0.12);'
            'border-radius:4px 18px 18px 18px;padding:1rem 1.3rem;max-width:85%;'
            'font-size:0.92rem;color:#c8c8e8;line-height:1.8">'
            + entry['answer'] +
            '</div></div>',
            unsafe_allow_html=True
        )

        # Sources
        if entry.get("sources"):
            srcs = entry["sources"][:3]
            st.markdown(
                '<div style="margin-left:38px;margin-top:0.4rem;margin-bottom:1.2rem">'
                '<div style="font-size:0.6rem;font-weight:600;letter-spacing:0.12em;'
                'text-transform:uppercase;color:#2e2e4e;font-family:monospace;'
                'display:flex;align-items:center;gap:8px;margin-bottom:0.6rem">'
                '&#9672; Sources'
                '<span style="flex:1;height:0.5px;background:rgba(99,102,241,0.15)"></span>'
                '</div></div>',
                unsafe_allow_html=True
            )
            sc = st.columns(len(srcs))
            for i, src in enumerate(srcs):
                with sc[i]:
                    st.markdown(
                        f'<a href="{src["url"]}" target="_blank" style="'
                        'background:rgba(99,102,241,0.05);'
                        'border:0.5px solid rgba(99,102,241,0.12);'
                        'border-radius:10px;padding:0.8rem 0.9rem;display:block;'
                        'text-decoration:none;margin-bottom:0.5rem;'
                        'transition:border-color 0.2s,transform 0.18s,background 0.2s"'
                        f' onmouseover="this.style.borderColor=\'rgba(99,102,241,0.4)\';this.style.transform=\'translateY(-2px)\';this.style.background=\'rgba(99,102,241,0.1)\'"'
                        f' onmouseout="this.style.borderColor=\'rgba(99,102,241,0.12)\';this.style.transform=\'none\';this.style.background=\'rgba(99,102,241,0.05)\'">'
                        f'<div style="font-size:0.58rem;font-weight:600;letter-spacing:0.1em;'
                        f'text-transform:uppercase;color:#6366f1;margin-bottom:4px;font-family:monospace">{src["source"]}</div>'
                        f'<div style="font-size:0.8rem;color:#c8c8e8;line-height:1.4;'
                        f'display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-bottom:5px">{src["title"]}</div>'
                        '<div style="font-size:0.68rem;color:#a855f7;font-weight:500">&#8599; Read article</div>'
                        '</a>',
                        unsafe_allow_html=True
                    )

    # Ask bar
    st.markdown('<div style="height:1rem"></div>', unsafe_allow_html=True)
    st.markdown(ASK_BAR_READY if st.session_state.ready else ASK_BAR_WAIT, unsafe_allow_html=True)

    qc, bc = st.columns([5, 1])
    with qc:
        question = st.text_input("q",
            placeholder="What are the latest updates?" if st.session_state.ready else "Fetch news first...",
            key="q_main",
            disabled=not st.session_state.ready)
    with bc:
        st.markdown('<div style="height:1.72rem"></div>', unsafe_allow_html=True)
        st.markdown('<div class="ask-btn">', unsafe_allow_html=True)
        ask_btn = st.button("Ask &#9889;", use_container_width=True, disabled=not st.session_state.ready)
        st.markdown('</div>', unsafe_allow_html=True)

    if ask_btn and question.strip():
        with st.spinner("Searching & generating..."):
            result = ask(question)
        st.session_state.chat_history.append({
            "question": question,
            "answer":   result["answer"],
            "sources":  result.get("sources", [])
        })
        st.rerun()

    st.markdown(TICKER_HTML, unsafe_allow_html=True)
    st.markdown('<div style="height:3rem"></div>', unsafe_allow_html=True)
