"""
NexusMind — AI Knowledge Graph
Futuristic Metallic Edition v6.0
"""

import streamlit as st
import sqlite3, uuid, random, math, os, requests, json
from datetime import datetime
from typing import List, Dict, Optional, Tuple

import plotly.graph_objects as go

# ───────────────────────────────────────────────────────────────────────────
# PAGE
# ───────────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="NexusMind", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")

# ───────────────────────────────────────────────────────────────────────────
# CONFIG  — gemma4 via Ollama Cloud (api.ollama.com)
# ───────────────────────────────────────────────────────────────────────────
OLLAMA_KEY    = os.environ.get("OLLAMA_API_KEY", "b117374824f44759814e650506d37dd4.-u-we1JGZRIz1KJU9HKaEcDp")
OLLAMA_URL    = os.environ.get("OLLAMA_BASE_URL", os.environ.get("OLLAMA_API_BASE_URL", "https://api.ollama.com")).strip()
OLLAMA_MODEL  = os.environ.get("OLLAMA_MODEL", "gemma4:31b")
HF_TOKEN      = os.environ.get("HF_TOKEN", os.environ.get("HUGGINGFACEHUB_API_TOKEN"))
HF_MODEL      = "Qwen/Qwen2.5-0.5B-Instruct"

# ───────────────────────────────────────────────────────────────────────────
# FUTURISTIC METALLIC DARK CSS — SHARP 90° CORNERS, GOLD/SILVER/WHITE BORDERS
# ───────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');

html,body,[class*="css"]{font-family:'Inter',sans-serif!important}

/* ── Background ── */
.stApp{
    background:#080c18!important;
    background-image:
        radial-gradient(ellipse 80% 50% at 15% 10%,rgba(234,179,8,.04),transparent),
        radial-gradient(ellipse 60% 40% at 85% 5%,rgba(148,163,184,.03),transparent),
        radial-gradient(ellipse 50% 60% at 50% 100%,rgba(234,179,8,.02),transparent)!important
}

/* ── Sidebar ── */
[data-testid="stSidebar"]{
    background:#0a0e1a!important;
    border-right:1px solid #1a2035!important
}
[data-testid="stSidebar"]>div:first-child{padding-top:1.2rem!important}

/* ── Typography ── */
h1,h2,h3,h4{color:#f8fafc!important;font-weight:800!important;letter-spacing:-.02em!important}

/* ── SHARP BOX — 0px radius, metallic border ── */
.box{
    background:#0f1525!important;
    border:1px solid #1e2740!important;
    border-radius:0px!important;
    box-shadow:0 0 0 1px rgba(234,179,8,.04),0 2px 8px rgba(0,0,0,.35)!important;
    transition:all .2s ease!important
}
.box:hover{
    border-color:#2d3a5c!important;
    box-shadow:0 0 0 1px rgba(234,179,8,.08),0 4px 16px rgba(0,0,0,.45)!important
}

/* ── METALLIC ACCENT BOX ── */
.box-gold{
    background:#0f1525!important;
    border:1px solid #1e2740!important;
    border-left:3px solid #eab308!important;
    border-radius:0px!important;
    box-shadow:0 0 0 1px rgba(234,179,8,.06),0 2px 8px rgba(0,0,0,.35)!important
}
.box-silver{
    background:#0f1525!important;
    border:1px solid #1e2740!important;
    border-left:3px solid #94a3b8!important;
    border-radius:0px!important;
    box-shadow:0 0 0 1px rgba(148,163,184,.06),0 2px 8px rgba(0,0,0,.35)!important
}
.box-white{
    background:#0f1525!important;
    border:1px solid #1e2740!important;
    border-left:3px solid #f1f5f9!important;
    border-radius:0px!important;
    box-shadow:0 0 0 1px rgba(241,245,249,.06),0 2px 8px rgba(0,0,0,.35)!important
}
.box-cyan{
    background:#0f1525!important;
    border:1px solid #1e2740!important;
    border-left:3px solid #06b6d4!important;
    border-radius:0px!important;
    box-shadow:0 0 0 1px rgba(6,182,212,.06),0 2px 8px rgba(0,0,0,.35)!important
}

/* ── Buttons — sharp, metallic glow ── */
.stButton>button{
    border-radius:0px!important;font-weight:700!important;font-size:.8rem!important;
    letter-spacing:.04em!important;padding:8px 16px!important;border:none!important;
    background:#0f1525!important;color:#f1f5f9!important;
    border:1px solid #eab308!important;
    box-shadow:0 0 8px rgba(234,179,8,.15),inset 0 1px 0 rgba(255,255,255,.03)!important;
    transition:all .15s ease!important
}
.stButton>button:hover{
    background:#1a2035!important;
    border-color:#fbbf24!important;
    box-shadow:0 0 12px rgba(234,179,8,.25),inset 0 1px 0 rgba(255,255,255,.05)!important;
    transform:translateY(-1px)!important
}

.stButton>button[kind="secondary"]{
    background:#0f1525!important;color:#94a3b8!important;
    border:1px solid #334155!important;box-shadow:none!important
}
.stButton>button[kind="secondary"]:hover{
    background:#1a2035!important;color:#e2e8f0!important;border-color:#475569!important
}

/* ── Text Inputs — sharp, dark, gold focus ── */
.stTextInput>div>div>input,.stTextArea>div>div>textarea{
    background:#0c1220!important;
    border:1px solid #2d3a5c!important;
    border-radius:0px!important;
    color:#f8fafc!important;
    font-weight:500!important;
    padding:8px 12px!important;
    box-shadow:inset 0 1px 2px rgba(0,0,0,.25)!important
}
.stTextInput>div>div>input:focus,.stTextArea>div>div>textarea:focus{
    border-color:#eab308!important;
    box-shadow:0 0 0 2px rgba(234,179,8,.1),inset 0 1px 2px rgba(0,0,0,.25)!important
}
::placeholder{color:#475569!important}

/* ── SELECTBOX — proper styling ── */
/* The selectbox widget container */
.stSelectbox>div>div[data-baseweb="select"]{
    background:#0c1220!important;
    border:1px solid #2d3a5c!important;
    border-radius:0px!important
}
/* The selected value text inside the selectbox */
.stSelectbox [data-baseweb="select"] [data-testid="stMarkdownContainer"] p,
.stSelectbox [data-baseweb="select"] span,
.stSelectbox [data-baseweb="select"] input{
    color:#f8fafc!important;
    background:transparent!important
}
/* The dropdown popup */
[data-baseweb="menu"]{
    background:#0c1220!important;
    border:1px solid #2d3a5c!important;
    border-radius:0px!important
}
[data-baseweb="menu"] li{
    color:#f8fafc!important;
    background:#0c1220!important
}
[data-baseweb="menu"] li:hover{
    background:#1a2035!important;
    color:#eab308!important
}

/* ── Labels ── */
.stTextInput label,.stTextArea label,.stSelectbox label,.stSlider label{
    color:#94a3b8!important;
    font-weight:600!important;
    font-size:.75rem!important;
    text-transform:uppercase!important;
    letter-spacing:.08em!important
}

/* ── ACTIVE TAB BUTTON styling (custom nav) ── */
button[kind="primary"] {
    background:#0f1525!important;
    color:#eab308!important;
    border:1px solid #eab308!important;
    box-shadow:0 0 12px rgba(234,179,8,.2),inset 0 1px 0 rgba(255,255,255,.05)!important
}
button[kind="secondary"] {
    background:#0f1525!important;
    color:#94a3b8!important;
    border:1px solid #334155!important;
    box-shadow:none!important
}

/* ── Tags ── */
.tag{display:inline-flex;align-items:center;gap:4px;padding:3px 10px;border-radius:0px;
    font-size:.65rem;font-weight:700;font-family:'JetBrains Mono',monospace;letter-spacing:.04em;
    border:1px solid transparent;transition:all .15s ease}
.tag-gold{background:rgba(234,179,8,.08);color:#eab308;border-color:rgba(234,179,8,.3)}
.tag-green{background:rgba(16,185,129,.08);color:#34d399;border-color:rgba(16,185,129,.3)}
.tag-orange{background:rgba(245,158,11,.08);color:#fbbf24;border-color:rgba(245,158,11,.3)}
.tag-purple{background:rgba(139,92,246,.08);color:#a78bfa;border-color:rgba(139,92,246,.3)}
.tag-red{background:rgba(239,68,68,.08);color:#f87171;border-color:rgba(239,68,68,.3)}
.tag-cyan{background:rgba(6,182,212,.08);color:#22d3ee;border-color:rgba(6,182,212,.3)}

/* ── Metric Cards — sharp, metallic border ── */
.mcard{
    background:#0f1525;border:1px solid #1e2740;
    border-radius:0px;padding:18px 14px;text-align:center;
    box-shadow:0 0 0 1px rgba(234,179,8,.04),0 2px 8px rgba(0,0,0,.3);
    transition:all .2s ease
}
.mcard:hover{
    border-color:#2d3a5c;
    box-shadow:0 0 0 1px rgba(234,179,8,.08),0 4px 16px rgba(0,0,0,.4)
}
.mcard .v{font-size:1.5rem;font-weight:800;letter-spacing:-.02em;line-height:1;color:#f1f5f9}
.mcard .l{color:#64748b;font-size:.6rem;font-weight:700;margin-top:8px;text-transform:uppercase;letter-spacing:.12em}

/* ── Chat Bubbles ── */
.cu{background:#0f1525;color:#eab308;padding:10px 14px;
    border:1px solid #eab308;border-radius:0px;margin:5px 0 5px auto;max-width:72%;
    font-weight:600;font-size:.85rem;line-height:1.5;
    box-shadow:0 0 8px rgba(234,179,8,.1)}
.ca{background:#0f1525;color:#e2e8f0;padding:10px 14px;border:1px solid #334155;border-radius:0px;
    margin:5px auto 5px 0;max-width:72%;
    font-weight:500;font-size:.85rem;line-height:1.55;box-shadow:0 2px 8px rgba(0,0,0,.2)}

/* ── Animations ── */
@keyframes fu{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.fu{animation:fu .35s ease-out forwards}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
.pulse{animation:pulse 2s ease-in-out infinite}

/* ── Scrollbar ── */
::-webkit-scrollbar{width:4px;height:4px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:#2d3a5c;border-radius:0px}
::-webkit-scrollbar-thumb:hover{background:#475569}

/* ── Expander ── */
.streamlit-expanderHeader{background:#0f1525!important;border-radius:0px!important;
    border:1px solid #1e2740!important;color:#e2e8f0!important;
    font-weight:700!important;padding:10px 14px!important}

/* ── Alerts ── */
.stAlert{border-radius:0px!important;border:1px solid #1e2740!important;
    background:#0f1525!important}
.stAlert [data-testid="stAlertContent"]{color:#e2e8f0!important}

/* ── Divider ── */
hr{border:none!important;height:1px!important;
    background:linear-gradient(90deg,transparent,#2d3a5c,transparent)!important;margin:16px 0!important}

/* ── Graph Box ── */
.gbox{background:#0f1525;border:1px solid #1e2740;border-radius:0px;padding:14px;
    box-shadow:0 2px 8px rgba(0,0,0,.25)}

/* ── Status Pills ── */
.pill{display:inline-flex;align-items:center;gap:5px;padding:3px 10px;border-radius:0px;
    font-size:.62rem;font-weight:700;font-family:'JetBrains Mono',monospace;
    border:1px solid #2d3a5c;background:#0c1220}
.pill .dot{width:6px;height:6px;border-radius:0px;display:inline-block}
.pill-green .dot{background:#10b981;box-shadow:0 0 4px rgba(16,185,129,.4)}
.pill-gold .dot{background:#eab308;box-shadow:0 0 4px rgba(234,179,8,.4)}
.pill-orange .dot{background:#f59e0b;box-shadow:0 0 4px rgba(245,158,11,.4)}
.pill-red .dot{background:#ef4444;box-shadow:0 0 4px rgba(239,68,68,.4)}

/* ── Slider ── */
.stSlider>div>div>div{background:#eab308!important}

/* ── Dataframe ── */
[data-testid="stDataFrame"]{border-radius:0px!important;overflow:hidden!important;border:1px solid #1e2740!important}
[data-testid="stDataFrame"] th{background:#0f1525!important;color:#64748b!important;
    font-weight:700!important;font-size:.62rem!important;text-transform:uppercase!important;
    letter-spacing:.08em!important;border-bottom:1px solid #1e2740!important}
[data-testid="stDataFrame"] td{background:#0c1220!important;color:#94a3b8!important;
    font-weight:500!important;border-bottom:1px solid #1a2035!important}

/* ── SCROLLING ── */
[data-testid="stAppViewContainer"]{
    overflow-y:auto!important;
    max-height:100vh!important
}
.main .block-container{
    overflow-y:auto!important;
    max-height:100vh!important;
    padding-bottom:80px!important
}

/* ── CUSTOM TAB NAV ── */
.tab-nav{display:flex;gap:0;border-bottom:2px solid #1e2740;margin-bottom:16px}
.tab-btn{
    flex:1;text-align:center;padding:10px 12px;
    background:transparent;border:none;border-bottom:2px solid transparent;
    color:#64748b!important;font-weight:700;font-size:.75rem;cursor:pointer;
    transition:all .15s ease;font-family:'Inter',sans-serif;
    text-transform:uppercase;letter-spacing:.04em
}
.tab-btn:hover{color:#94a3b8!important;background:rgba(234,179,8,.03)!important}
.tab-btn.active{color:#eab308!important;background:rgba(234,179,8,.05)!important;border-bottom-color:#eab308!important}
</style>
""", unsafe_allow_html=True)

# ───────────────────────────────────────────────────────────────────────────
# DATABASE
# ───────────────────────────────────────────────────────────────────────────
DB_PATH = "nexusmind.db"

@st.cache_resource
def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    c = get_db().cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS nodes (
        id TEXT PRIMARY KEY, title TEXT NOT NULL, content TEXT,
        node_type TEXT DEFAULT 'note', tags TEXT,
        created_at TEXT, updated_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS edges (
        id TEXT PRIMARY KEY, source_id TEXT NOT NULL, target_id TEXT NOT NULL,
        relation TEXT DEFAULT 'related', created_at TEXT,
        FOREIGN KEY(source_id) REFERENCES nodes(id) ON DELETE CASCADE,
        FOREIGN KEY(target_id) REFERENCES nodes(id) ON DELETE CASCADE)""")
    get_db().commit()

init_db()

# ───────────────────────────────────────────────────────────────────────────
# CRUD
# ───────────────────────────────────────────────────────────────────────────
def create_node(title, content, ntype="note", tags=""):
    nid = str(uuid.uuid4())[:8]
    now = datetime.now().isoformat()
    get_db().execute("INSERT INTO nodes VALUES (?,?,?,?,?,?,?)", (nid, title, content, ntype, tags, now, now))
    get_db().commit()
    return nid

def all_nodes():
    return [dict(r) for r in get_db().execute("SELECT * FROM nodes ORDER BY updated_at DESC").fetchall()]

def get_node(nid):
    r = get_db().execute("SELECT * FROM nodes WHERE id=?", (nid,)).fetchone()
    return dict(r) if r else None

def update_node(nid, **kwargs):
    fields = [f"{k}=?" for k,v in kwargs.items() if v is not None]
    params = [v for v in kwargs.values() if v is not None]
    if fields:
        params.append(datetime.now().isoformat())
        params.append(nid)
        get_db().execute(f"UPDATE nodes SET {', '.join(fields)}, updated_at=? WHERE id=?", params)
        get_db().commit()

def del_node(nid):
    get_db().execute("DELETE FROM edges WHERE source_id=? OR target_id=?", (nid, nid))
    get_db().execute("DELETE FROM nodes WHERE id=?", (nid,))
    get_db().commit()

def search_nodes(q):
    p = f"%{q}%"
    return [dict(r) for r in get_db().execute(
        "SELECT * FROM nodes WHERE title LIKE ? OR content LIKE ? OR tags LIKE ? ORDER BY updated_at DESC",
        (p,p,p)).fetchall()]

def create_edge(sid, tid, rel="related"):
    eid = str(uuid.uuid4())[:8]
    get_db().execute("INSERT INTO edges VALUES (?,?,?,?,?)",
        (eid, sid, tid, rel, datetime.now().isoformat()))
    get_db().commit()
    return eid

def all_edges():
    return [dict(r) for r in get_db().execute("SELECT * FROM edges").fetchall()]

def node_edges(nid):
    return [dict(r) for r in get_db().execute(
        "SELECT * FROM edges WHERE source_id=? OR target_id=?", (nid,nid)).fetchall()]

def del_edge(eid):
    get_db().execute("DELETE FROM edges WHERE id=?", (eid,))
    get_db().commit()

# ───────────────────────────────────────────────────────────────────────────
# AI
# ───────────────────────────────────────────────────────────────────────────
def _ollama_generate(prompt, model=None, max_tokens=300, temperature=0.4):
    dynamic_url = st.session_state.get("ollama_url_input", OLLAMA_URL or "").strip()
    if not dynamic_url:
        return None
    url = dynamic_url.rstrip("/") + "/api/generate"
    try:
        r = requests.post(url,
            headers={"Authorization": f"Bearer {OLLAMA_KEY}", "Content-Type": "application/json"},
            json={"model": model or OLLAMA_MODEL, "prompt": prompt, "stream": False,
                  "options": {"num_predict": max_tokens, "temperature": temperature}},
            timeout=60)
        r.raise_for_status()
        return r.json().get("response", "").strip()
    except Exception as e:
        return f"[Ollama Error: {str(e)[:100]}]"

def _hf_generate(prompt, max_tokens=300, temperature=0.4):
    if not HF_TOKEN:
        return None
    try:
        from huggingface_hub import InferenceClient
        client = InferenceClient(token=HF_TOKEN)
        return client.text_generation(
            prompt, model=HF_MODEL, max_new_tokens=max_tokens,
            temperature=temperature, do_sample=True
        ).strip()
    except Exception as e:
        return f"[HF Error: {str(e)[:100]}]"

def ai_generate(prompt, max_tokens=300, temperature=0.4):
    result = _ollama_generate(prompt, max_tokens=max_tokens, temperature=temperature)
    if result and not result.startswith("["):
        return result, "ollama"
    result = _hf_generate(prompt, max_tokens, temperature)
    if result and not result.startswith("["):
        return result, "huggingface"
    return "AI unavailable. Set OLLAMA_BASE_URL or ensure HF_TOKEN is present.", "unavailable"

def ai_summarize(text, max_tokens=200):
    p = f"Summarize concisely:\n\n{text[:3000]}\n\nSummary:"
    return ai_generate(p, max_tokens=max_tokens, temperature=0.3)

def ai_qa(question, context, max_tokens=400):
    p = f"""You are NexusMind. Answer based ONLY on context below. Be concise and accurate.

Context:
{context[:4000]}

Question: {question}

Answer:"""
    return ai_generate(p, max_tokens=max_tokens, temperature=0.35)

def ai_tags(title, content):
    p = f"Suggest 3-5 tags as comma-separated list. Return ONLY tags.\n\nTitle: {title}\nContent: {content[:350]}\n\nTags:"
    return ai_generate(p, max_tokens=35, temperature=0.2)

def suggest_links(nid, nodes):
    target = get_node(nid)
    if not target:
        return []
    ttext = (target.get("title","") + " " + target.get("content","")).lower()
    out = []
    for n in nodes:
        if n["id"] == nid:
            continue
        ntext = (n.get("title","") + " " + n.get("content","")).lower()
        tw = set(w for w in ttext.split() if len(w) > 3)
        nw = set(w for w in ntext.split() if len(w) > 3)
        overlap = len(tw & nw)
        if overlap >= 2:
            out.append((n["id"], n["title"], overlap))
    out.sort(key=lambda x: x[2], reverse=True)
    return [(a,b) for a,b,_ in out[:5]]

# ───────────────────────────────────────────────────────────────────────────
# GRAPH
# ───────────────────────────────────────────────────────────────────────────
def build_graph():
    nodes = all_nodes(); edges = all_edges()
    if not nodes:
        return None
    N = len(nodes)
    pos = {}
    for i,n in enumerate(nodes):
        a = 2*math.pi*i/max(N,1)
        pos[n["id"]] = (3.2*math.cos(a), 3.2*math.sin(a))
    colors = {"note":"#3b82f6","idea":"#a78bfa","research":"#10b981","meeting":"#f59e0b",
              "code":"#f97316","article":"#06b6d4","book":"#ec4899","person":"#eab308"}
    nx,ny,nt,nc,ns,nh = [],[],[],[],[],[]
    for n in nodes:
        x,y = pos[n["id"]]
        nx.append(x); ny.append(y)
        nt.append(n["title"][:24])
        t = n.get("node_type","note")
        nc.append(colors.get(t,"#3b82f6"))
        c = len([e for e in edges if e["source_id"]==n["id"] or e["target_id"]==n["id"]])
        ns.append(18 + c*8)
        nh.append(f"<b>{n['title']}</b><br>Type: {t.upper()}<br>Tags: {n.get('tags','')}")
    ex,ey = [],[]
    for e in edges:
        if e["source_id"] in pos and e["target_id"] in pos:
            x0,y0 = pos[e["source_id"]]; x1,y1 = pos[e["target_id"]]
            ex.extend([x0,x1,None]); ey.extend([y0,y1,None])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ex,y=ey,mode='lines',
        line=dict(color='rgba(45,58,92,.35)',width=1),hoverinfo='none',showlegend=False))
    fig.add_trace(go.Scatter(x=nx,y=ny,mode='markers+text',
        marker=dict(size=ns,color=nc,line=dict(color='rgba(241,245,249,.5)',width=1.5),opacity=.9),
        text=nt,textposition="top center",textfont=dict(size=8,color="#94a3b8",family="Inter"),
        hovertemplate="%{customdata}<extra></extra>",customdata=nh,showlegend=False))
    fig.update_layout(showlegend=False,plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
        yaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
        margin=dict(l=8,r=8,t=8,b=8),height=540,dragmode='pan',hovermode='closest')
    return fig

# ───────────────────────────────────────────────────────────────────────────
# SAMPLE DATA
# ───────────────────────────────────────────────────────────────────────────
def seed_data():
    if all_nodes():
        return
    data = [
        ("Neural Networks","Neural networks are computing systems inspired by biological neural networks. They consist of interconnected nodes organized in layers. Deep learning uses multiple hidden layers to extract hierarchical features. Key architectures include CNNs for vision, RNNs for sequences, and Transformers for NLP.","research","deep-learning,neural-networks,ai"),
        ("Attention Is All You Need","The Transformer architecture introduced in 2017 revolutionized NLP by replacing RNNs with self-attention. Multi-head attention allows the model to focus on different parts simultaneously. Foundation for GPT, BERT, and modern LLMs.","article","nlp,transformers,attention"),
        ("Project Alpha","Q1: Data collection & preprocessing. Q2: Model training, evaluation, hyperparameter tuning. Q3: Deployment with Docker, monitoring with Prometheus. Milestones: baseline Q1, production pipeline Q3, 95% accuracy target.","note","project,roadmap,mlops"),
        ("AI Strategy Meeting","Attendees: Sarah Chen (Lead ML), Mike Ross (PM), Alex Kim (Data Science). Topics: RAG pipeline, vector DB selection, evaluation metrics. Decisions: Use sentence-transformers, prototype by next sprint.","meeting","strategy,rag,decisions"),
        ("Python Best Practices","1. Type hints for clarity. 2. Dataclasses over raw dicts. 3. Context managers for resources. 4. PEP 8 + black + isort + flake8. 5. Google-style docstrings. 6. pytest with fixtures.","code","python,best-practices,style"),
        ("Docker Development","docker build -t myapp .\ndocker run -p 8080:8080 --env-file .env myapp\ndocker-compose up -d --build\nUse multi-stage builds. Health checks in compose.","code","docker,devops,deployment"),
        ("Team Directory","Sarah Chen — Lead ML Engineer\nMike Ross — Product Manager\nAlex Kim — Data Scientist\nLisa Wang — DevOps Engineer\nJames Park — Frontend Lead","person","team,contacts,directory"),
        ("Graph Design Patterns","1) Star pattern — central entity with attributes. 2) Chain pattern — sequential relationships. 3) Mesh pattern — fully connected cluster. 4) Tree pattern — hierarchical taxonomy. 5) Bipartite — linking two entity types.","research","knowledge-graph,patterns,theory"),
    ]
    nids = [create_node(t,c,nt,tg) for t,c,nt,tg in data]
    links = [(0,1,"cites"),(0,4,"references"),(2,0,"uses"),(2,3,"discussed_in"),
             (3,1,"mentions"),(4,5,"related"),(6,3,"attended"),(7,0,"describes"),(7,2,"applies_to")]
    for s,t,r in links:
        create_edge(nids[s], nids[t], r)

# ───────────────────────────────────────────────────────────────────────────
# UI HELPERS
# ───────────────────────────────────────────────────────────────────────────
TC = {"note":"tag-gold","idea":"tag-purple","research":"tag-green","meeting":"tag-orange",
      "code":"tag-gold","article":"tag-cyan","book":"tag-red","person":"tag-purple"}
TI = {"note":"📝","idea":"💡","research":"🔬","meeting":"🤝","code":"💻","article":"📄","book":"📚","person":"👤"}

def badge(ntype, text=None):
    return f'<span class="tag {TC.get(ntype,"tag-gold")}">{text or ntype.upper()}</span>'

def node_card(node, edges_list, full=True):
    ntype = node.get("node_type","note")
    tags = " ".join([badge(ntype, t.strip()) for t in node.get("tags","").split(",") if t.strip()][:4])
    conn = len([e for e in edges_list if e["source_id"]==node["id"] or e["target_id"]==node["id"]])
    created = node.get("created_at","")[:10]
    icon = TI.get(ntype, "📝")
    content = node.get("content","")
    if not full and len(content) > 160:
        content = content[:160] + "..."

    st.markdown(f"""
    <div class="box fu" style="padding:16px;margin-bottom:10px">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:6px;gap:10px">
            <div style="flex:1;min-width:0">
                <div style="font-weight:800;font-size:.95rem;color:#f1f5f9;display:flex;align-items:center;gap:6px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">
                    <span style="font-size:1.05rem;flex-shrink:0">{icon}</span>
                    <span style="overflow:hidden;text-overflow:ellipsis">{node['title']}</span>
                </div>
                <div style="font-size:.6rem;color:#475569;font-weight:700;margin-top:4px;display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-family:'JetBrains Mono',monospace;letter-spacing:.04em">
                    <span class="pill"><span class="dot" style="background:#eab308"></span>{node['id']}</span>
                    <span class="pill"><span class="dot" style="background:#10b981"></span>{created}</span>
                    <span class="pill"><span class="dot" style="background:#f59e0b"></span>{conn} links</span>
                </div>
            </div>
            {badge(ntype)}
        </div>
        <div style="color:#94a3b8;font-size:.8rem;line-height:1.6;font-weight:400">{content}</div>
        <div style="margin-top:10px">{tags}</div>
    </div>
    """, unsafe_allow_html=True)

    if full:
        c1,c2,c3,c4,c5 = st.columns([1,1,1,1,1])
        with c1:
            if st.button("✏️", key=f"e_{node['id']}", use_container_width=True):
                st.session_state[f"editing_{node['id']}"] = True
                st.rerun()
        with c2:
            if st.button("🗑️", key=f"d_{node['id']}", use_container_width=True):
                del_node(node["id"])
                st.success("Deleted")
                st.rerun()
        with c3:
            if st.button("🔗", key=f"l_{node['id']}", use_container_width=True):
                st.session_state[f"linking_{node['id']}"] = True
                st.rerun()
        with c4:
            if st.button("✨", key=f"s_{node['id']}", use_container_width=True):
                with st.spinner("Summarizing..."):
                    result, src = ai_summarize(node.get("content",""))
                st.session_state[f"sum_{node['id']}"] = result
                st.session_state[f"sum_src_{node['id']}"] = src
                st.rerun()
        with c5:
            if st.button("🔮", key=f"sg_{node['id']}", use_container_width=True):
                with st.spinner("Analyzing..."):
                    sug = suggest_links(node["id"], all_nodes())
                st.session_state[f"sg_{node['id']}"] = sug
                st.rerun()

        # summary
        if f"sum_{node['id']}" in st.session_state:
            src_l = {"huggingface":"HF","ollama":"OLLAMA","unavailable":"OFFLINE"}
            src = st.session_state.get(f"sum_src_{node['id']}", "unavailable")
            st.markdown(f"""
            <div class="box-gold" style="padding:14px;margin:8px 0">
                <div style="font-weight:800;color:#eab308;font-size:.72rem;margin-bottom:4px;display:flex;align-items:center;gap:6px;font-family:'JetBrains Mono',monospace">
                    <span>✨</span> AI SUMMARY <span style="font-size:.58rem;color:#475569;margin-left:auto;text-transform:uppercase">{src_l.get(src,src)}</span>
                </div>
                <div style="color:#e2e8f0;font-size:.78rem;line-height:1.6">{st.session_state[f"sum_{node['id']}"]}</div>
            </div>
            """, unsafe_allow_html=True)

        # suggestions
        if f"sg_{node['id']}" in st.session_state:
            sug = st.session_state[f"sg_{node['id']}"]
            if sug:
                st.markdown('<div style="font-weight:700;color:#a78bfa;font-size:.7rem;margin:8px 0 4px;font-family:\'JetBrains Mono\',monospace;letter-spacing:.04em">🔮 SUGGESTED LINKS</div>', unsafe_allow_html=True)
                for sid, stitle in sug:
                    c1, c2 = st.columns([4,1])
                    with c1:
                        n = get_node(sid)
                        icon2 = TI.get(n.get("node_type","note"),"📝") if n else "📝"
                        st.markdown(f'<span class="tag tag-purple">{icon2} {stitle}</span>', unsafe_allow_html=True)
                    with c2:
                        if st.button("Link", key=f"cn_{node['id']}_{sid}"):
                            create_edge(node["id"], sid, "related")
                            st.success("Linked!")
                            st.rerun()
            else:
                st.info("No strong matches.")

        # edit form
        if st.session_state.get(f"editing_{node['id']}", False):
            with st.form(key=f"ef_{node['id']}"):
                st.markdown('<div style="font-weight:800;color:#f1f5f9;font-size:.88rem;margin-bottom:8px">✏️ Edit Node</div>', unsafe_allow_html=True)
                et = st.text_input("Title", value=node["title"])
                ec = st.text_area("Content", value=node.get("content",""), height=120)
                types = ["note","idea","research","meeting","code","article","book","person"]
                ey = st.selectbox("Type", types, index=types.index(ntype))
                e_tags = st.text_input("Tags", value=node.get("tags",""))
                c1, c2 = st.columns(2)
                with c1:
                    if st.form_submit_button("💾 Save", use_container_width=True):
                        update_node(node["id"], title=et, content=ec, node_type=ey, tags=e_tags)
                        del st.session_state[f"editing_{node['id']}"]
                        st.success("Saved!")
                        st.rerun()
                with c2:
                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                        del st.session_state[f"editing_{node['id']}"]
                        st.rerun()

        # link form
        if st.session_state.get(f"linking_{node['id']}", False):
            others = [n for n in all_nodes() if n["id"] != node["id"]]
            if others:
                st.markdown('<div style="font-weight:800;color:#f1f5f9;font-size:.85rem;margin:8px 0">🔗 Create Connection</div>', unsafe_allow_html=True)
                tgt = st.selectbox("Target", options=[n["id"] for n in others],
                    format_func=lambda x: f"{TI.get(next((n['node_type'] for n in others if n['id']==x),'note'),'📝')} {next((n['title'] for n in others if n['id']==x),x)}",
                    key=f"lt_{node['id']}")
                rel = st.selectbox("Relation", ["related","references","cites","uses","discussed_in","attended","mentions","parent_of","child_of","inspired_by"],
                    key=f"lr_{node['id']}")
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✅ Connect", key=f"lc_{node['id']}", use_container_width=True):
                        create_edge(node["id"], tgt, rel)
                        del st.session_state[f"linking_{node['id']}"]
                        st.success("Connected!")
                        st.rerun()
                with c2:
                    if st.button("❌ Cancel", key=f"lcn_{node['id']}", use_container_width=True):
                        del st.session_state[f"linking_{node['id']}"]
                        st.rerun()
            else:
                st.info("No other nodes to link to.")
                if st.button("❌ Cancel", key=f"lcn2_{node['id']}"):
                    del st.session_state[f"linking_{node['id']}"]
                    st.rerun()

# ───────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ───────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding-bottom:18px">
        <div style="display:flex;align-items:center;gap:10px">
            <div style="width:40px;height:40px;border-radius:0px;background:#0f1525;border:1px solid #eab308;display:grid;place-items:center;color:#eab308;font-weight:900;font-size:1.2rem;box-shadow:0 0 8px rgba(234,179,8,.2)">🧠</div>
            <div>
                <div style="font-weight:900;font-size:1.05rem;color:#f1f5f9;letter-spacing:-.02em">NexusMind</div>
                <div style="font-size:.6rem;color:#64748b;font-weight:700;letter-spacing:.1em;font-family:'JetBrains Mono',monospace">AI KNOWLEDGE GRAPH</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    nodes = all_nodes(); edges = all_edges()
    st.markdown(f"""
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:14px">
        <div class="mcard"><div class="v">{len(nodes)}</div><div class="l">Nodes</div></div>
        <div class="mcard"><div class="v">{len(edges)}</div><div class="l">Links</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-weight:800;color:#f1f5f9;margin-bottom:10px;font-size:.72rem;letter-spacing:.08em;font-family:\'JetBrains Mono\',monospace'>⚡ QUICK ACTIONS</div>", unsafe_allow_html=True)

    # Quick actions that switch tabs
    if st.button("➕ New Node", use_container_width=True):
        st.session_state["active_tab"] = "Nodes"
        st.session_state["create_open"] = True
        st.rerun()
    if st.button("🔍 Search", use_container_width=True):
        st.session_state["active_tab"] = "Search"
        st.rerun()
    if st.button("📊 Graph", use_container_width=True):
        st.session_state["active_tab"] = "Graph"
        st.rerun()
    if st.button("🤖 AI Chat", use_container_width=True):
        st.session_state["active_tab"] = "AI"
        st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)
    if st.button("🌱 Seed Demo", use_container_width=True):
        seed_data()
        st.success("✅ 8 nodes loaded!")
        st.rerun()
    if st.button("💥 Clear All", use_container_width=True):
        get_db().execute("DELETE FROM edges")
        get_db().execute("DELETE FROM nodes")
        get_db().commit()
        st.success("Cleared!")
        st.rerun()

    # AI config
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-weight:800;color:#f1f5f9;margin-bottom:8px;font-size:.7rem;letter-spacing:.08em;font-family:\'JetBrains Mono\',monospace'>⚙️ AI ENGINE</div>", unsafe_allow_html=True)

    ollama_url_input = st.text_input("Ollama Base URL", value=OLLAMA_URL, placeholder="https://api.ollama.com", key="ollama_url_input")
    ollama_model_input = st.text_input("Model", value=OLLAMA_MODEL, placeholder="gemma4:31b", key="ollama_model_input")

    ollama_ok = bool(OLLAMA_URL)
    ollama_live = False
    if ollama_ok:
        try:
            r = requests.get(f"{OLLAMA_URL.rstrip('/')}/api/tags",
                headers={"Authorization": f"Bearer {OLLAMA_KEY}"}, timeout=5)
            ollama_live = r.status_code == 200
        except Exception:
            pass

    if ollama_live:
        pill_cls = "pill-green"
        ai_text = f"OLLAMA CLOUD ({OLLAMA_MODEL})"
    elif ollama_ok:
        pill_cls = "pill-orange"
        ai_text = f"OLLAMA ({OLLAMA_MODEL}) CHECK KEY"
    else:
        pill_cls = "pill-red"
        ai_text = "NO AI CONFIGURED"

    st.markdown(f"""
    <div class="box" style="padding:10px;margin-top:4px">
        <div style="display:flex;align-items:center;gap:6px;font-size:.65rem;font-weight:700;color:#94a3b8;font-family:'JetBrains Mono',monospace">
            <span class="pill {pill_cls}"><span class="dot"></span>{ai_text}</span>
        </div>
        <div style="font-size:.58rem;color:#475569;margin-top:6px;line-height:1.5;font-family:'JetBrains Mono',monospace">
            MODEL: <span style="color:#eab308">{OLLAMA_MODEL}</span><br>
            KEY: <span style="color:#eab308">{'YES' if OLLAMA_KEY else 'NO'}</span> · 
            LIVE: <span style="color:#eab308">{'YES' if ollama_live else 'NO'}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:.58rem;color:#475569;font-weight:600;line-height:1.4;margin-top:12px;font-family:'JetBrains Mono',monospace">
        <b style="color:#64748b">NexusMind v6.0</b><br>
        METALLIC · LabLabAI
    </div>
    """, unsafe_allow_html=True)

# ───────────────────────────────────────────────────────────────────────────
# HEADER
# ───────────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-bottom:22px">
    <div style="display:inline-flex;gap:6px;align-items:center;padding:4px 12px;border-radius:0px;background:#0f1525;border:1px solid #eab308;font-weight:800;color:#eab308;font-size:.62rem;margin-bottom:10px;letter-spacing:.08em;font-family:'JetBrains Mono',monospace">
        <span style="width:6px;height:6px;border-radius:0px;background:#10b981;display:inline-block;animation:pulse 2s infinite"></span>
        AI-POWERED KNOWLEDGE GRAPH
    </div>
    <h1 style="font-size:clamp(1.8rem,4vw,2.8rem);line-height:1.05;letter-spacing:-.03em;font-weight:900;margin-bottom:8px;color:#f1f5f9">
        Connect ideas.<br><span style="color:#eab308">Discover insights.</span>
    </h1>
    <p style="font-size:.85rem;line-height:1.65;color:#64748b;max-width:420px;font-weight:500">
        Centralize knowledge, link ideas with AI, and ask questions through RAG — all in one metallic interface.
    </p>
</div>
""", unsafe_allow_html=True)

# ───────────────────────────────────────────────────────────────────────────
# CUSTOM TAB NAVIGATION (session-state controlled)
# ───────────────────────────────────────────────────────────────────────────
TABS = ["Dashboard","Nodes","Graph","AI","Search"]
TAB_ICONS = {"Dashboard":"📊","Nodes":"📝","Graph":"🔗","AI":"🤖","Search":"🔍"}

# Initialize active tab
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Dashboard"

# Render tab buttons
cols = st.columns(len(TABS))
for i, tab_name in enumerate(TABS):
    with cols[i]:
        is_active = st.session_state.active_tab == tab_name
        btn_type = "primary" if is_active else "secondary"
        icon = TAB_ICONS[tab_name]
        if st.button(f"{icon} {tab_name}", type=btn_type, use_container_width=True, key=f"tab_{tab_name}"):
            st.session_state.active_tab = tab_name
            st.rerun()

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ───────────────────────────────────────────────────────────────────────────
# TAB CONTENT
# ───────────────────────────────────────────────────────────────────────────
active = st.session_state.active_tab

# ── TAB: DASHBOARD ────────────────────────────────────────────────────────
if active == "Dashboard":
    nodes = all_nodes(); edges = all_edges()
    tc = {}
    for n in nodes: tc[n.get("node_type","note")] = tc.get(n.get("node_type","note"),0)+1

    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f'<div class="mcard fu"><div class="v">{len(nodes)}</div><div class="l">Total Nodes</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="mcard fu"><div class="v">{len(edges)}</div><div class="l">Connections</div></div>', unsafe_allow_html=True)
    with c3:
        top = max(tc,key=tc.get).title() if tc else "—"
        st.markdown(f'<div class="mcard fu"><div class="v" style="font-size:1.1rem">{top}</div><div class="l">Most Common</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="mcard fu"><div class="v">{round(len(edges)/max(len(nodes),1),1)}</div><div class="l">Avg Links</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    cl, cr = st.columns([2,1])
    with cl:
        st.markdown('<div style="font-weight:900;font-size:.9rem;color:#f1f5f9;margin-bottom:10px;letter-spacing:-.01em">📚 Recent Nodes</div>', unsafe_allow_html=True)
        recent = nodes[:5]
        if not recent: st.info("No nodes yet. Seed demo data from sidebar.")
        for n in recent:
            ntype = n.get("node_type","note")
            tags = " ".join([badge(ntype, t.strip()) for t in n.get("tags","").split(",") if t.strip()][:3])
            conn = len([e for e in edges if e["source_id"]==n["id"] or e["target_id"]==n["id"]])
            icon = TI.get(ntype, "📝")
            st.markdown(f"""
            <div class="box fu" style="padding:12px;margin-bottom:8px">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:3px">
                    <div style="font-weight:700;font-size:.82rem;color:#f1f5f9;display:flex;align-items:center;gap:5px">
                        <span>{icon}</span> {n['title']}
                    </div>
                    {badge(ntype)}
                </div>
                <div style="color:#475569;font-size:.7rem;line-height:1.5;margin-bottom:4px;max-height:32px;overflow:hidden">{n.get('content','')[:120]}...</div>
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <div>{tags}</div>
                    <div style="font-size:.6rem;color:#475569;font-weight:700;font-family:'JetBrains Mono',monospace">🔗 {conn}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with cr:
        st.markdown('<div style="font-weight:900;font-size:.9rem;color:#f1f5f9;margin-bottom:10px;letter-spacing:-.01em">📈 Distribution</div>', unsafe_allow_html=True)
        if tc:
            labels, values = list(tc.keys()), list(tc.values())
            colors = ["#eab308","#a78bfa","#10b981","#f59e0b","#f97316","#06b6d4","#ec4899","#3b82f6"]
            fig = go.Figure(data=[go.Pie(labels=[l.title() for l in labels], values=values, hole=.52,
                marker_colors=colors[:len(labels)], textinfo='label+percent', textfont_size=9,
                textfont_color='#e2e8f0', hovertemplate='%{label}: %{value} nodes<extra></extra>')])
            fig.update_layout(showlegend=False, margin=dict(l=0,r=0,t=0,b=0), height=220,
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                annotations=[dict(text="Types",x=.5,y=.5,font_size=11,font_family="Inter",font_color="#475569",showarrow=False)])
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
        else: st.info("No data.")

        st.markdown("""
        <div class="box-cyan" style="padding:12px;margin-top:10px">
            <div style="font-weight:800;color:#f1f5f9;font-size:.7rem;margin-bottom:6px;font-family:'JetBrains Mono',monospace;letter-spacing:.04em">⚡ GUIDE</div>
            <div style="color:#475569;font-size:.62rem;line-height:1.55;font-weight:500">
                • <b>AI</b> tab → Summarize & ask questions<br>
                • <b>Graph</b> → Visualize connections<br>
                • <b>Nodes</b> → Create, edit, link ideas<br>
                • Set <b>Ollama URL</b> in sidebar for AI
            </div>
        </div>
        """, unsafe_allow_html=True)

# ── TAB: NODES ────────────────────────────────────────────────────────────
elif active == "Nodes":
    nodes = all_nodes()
    exp = st.session_state.get("create_open", False)
    with st.expander("➕ Create New Knowledge Node", expanded=exp):
        if "create_open" in st.session_state:
            del st.session_state["create_open"]
        c1, c2 = st.columns([3,1])
        with c1:
            nt = st.text_input("Title *", placeholder="Research on Quantum ML", key="nt")
            nc = st.text_area("Content *", placeholder="Enter knowledge...", height=140, key="nc")
        with c2:
            nty = st.selectbox("Type", ["note","idea","research","meeting","code","article","book","person"], key="nty")
            nta = st.text_input("Tags", placeholder="quantum, ml", key="nta")
            st.markdown("<div style='height:2px'></div>", unsafe_allow_html=True)
            ca1, ca2 = st.columns(2)
            with ca1:
                if st.button("✨ Auto", use_container_width=True):
                    if nt and nc:
                        with st.spinner("AI tagging..."):
                            tgs, src = ai_tags(nt, nc)
                        st.session_state["auto_tags"] = tgs
                        st.rerun()
                    else:
                        st.error("Need title + content")
            with ca2:
                if st.button("🚀 Create", type="primary", use_container_width=True):
                    if nt and nc:
                        tags = st.session_state.get("auto_tags", nta)
                        create_node(nt, nc, nty, tags)
                        if "auto_tags" in st.session_state:
                            del st.session_state["auto_tags"]
                        st.success("✅ Created!")
                        st.rerun()
                    else:
                        st.error("Title and content required.")
        if "auto_tags" in st.session_state:
            st.markdown(f'<div style="margin-top:4px"><span style="font-weight:700;color:#eab308;font-size:.65rem;font-family:\'JetBrains Mono\',monospace">🤖 SUGGESTED:</span> <span style="color:#64748b;font-size:.7rem">{st.session_state["auto_tags"]}</span></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown(f'<div style="font-weight:900;font-size:.92rem;color:#f1f5f9;margin-bottom:10px;letter-spacing:-.01em">📚 All Nodes <span style="color:#475569;font-size:.7rem">({len(nodes)})</span></div>', unsafe_allow_html=True)

    if not nodes: st.info("No nodes. Create one above or seed demo data.")
    else:
        edges_list = all_edges()
        for n in nodes:
            node_card(n, edges_list)
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

# ── TAB: GRAPH ────────────────────────────────────────────────────────────
elif active == "Graph":
    st.markdown('<div style="font-weight:900;font-size:.92rem;color:#f1f5f9;margin-bottom:4px;letter-spacing:-.01em">🔗 Interactive Knowledge Graph</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#475569;font-size:.68rem;font-weight:600;margin-bottom:10px">Pan, zoom, hover for details.</div>', unsafe_allow_html=True)

    fig = build_graph()
    if fig:
        st.markdown('<div class="gbox">', unsafe_allow_html=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":True, "scrollZoom":True})
        st.markdown('</div>', unsafe_allow_html=True)
    else: st.info("Create nodes and links to visualize. Seed demo data from sidebar.")

    edges_list = all_edges()
    if edges_list:
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.markdown('<div style="font-weight:900;font-size:.82rem;color:#f1f5f9;margin-bottom:8px">📋 Connections</div>', unsafe_allow_html=True)
        all_n = all_nodes()
        ed = []
        for e in edges_list:
            sn = next((n for n in all_n if n["id"]==e["source_id"]), None)
            tn = next((n for n in all_n if n["id"]==e["target_id"]), None)
            ed.append({
                "From": f"{TI.get(sn['node_type'] if sn else 'note','📝')} {sn['title'][:26] if sn else e['source_id'][:26]}",
                "Relation": e["relation"].upper(),
                "To": f"{TI.get(tn['node_type'] if tn else 'note','📝')} {tn['title'][:26] if tn else e['target_id'][:26]}",
            })
        st.dataframe(ed, use_container_width=True, hide_index=True, height=240)

# ── TAB: AI ───────────────────────────────────────────────────────────────
elif active == "AI":
    st.markdown('<div style="font-weight:900;font-size:.92rem;color:#f1f5f9;margin-bottom:3px;letter-spacing:-.01em">🤖 AI-Powered Tools</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#475569;font-size:.65rem;font-weight:600;margin-bottom:14px">Summarize nodes and ask questions about your knowledge base.</div>', unsafe_allow_html=True)

    at1, at2 = st.tabs(["📝 Summarize","❓ RAG Chat"])

    with at1:
        nodes = all_nodes()
        if not nodes:
            st.info("Create nodes first.")
        else:
            st.markdown('<div class="box" style="padding:14px;margin-bottom:12px">', unsafe_allow_html=True)
            st.markdown('<div style="font-weight:700;color:#94a3b8;font-size:.7rem;margin-bottom:8px;text-transform:uppercase;letter-spacing:.08em;font-family:\'JetBrains Mono\',monospace">📋 SELECT NODE TO SUMMARIZE</div>', unsafe_allow_html=True)

            node_options = [(n["id"], f"{TI.get(n.get('node_type','note'),'📝')}  {n['title']}") for n in nodes]
            sel = st.selectbox("Choose a node",
                options=[nid for nid,_ in node_options],
                format_func=lambda x: next((label for nid,label in node_options if nid==x), x),
                key="sumsel")
            st.markdown('</div>', unsafe_allow_html=True)

            node = get_node(sel)
            if node:
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:8px;margin:8px 0 12px 0">
                    <span style="font-size:1.2rem">{TI.get(node.get('node_type','note'),'📝')}</span>
                    <span style="font-weight:700;color:#f1f5f9;font-size:.9rem">{node['title']}</span>
                    <span class="tag tag-gold">{node.get('node_type','note').upper()}</span>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"""
                <div class="box" style="padding:14px;margin-bottom:10px">
                    <div style="color:#94a3b8;font-size:.78rem;line-height:1.6">{node.get('content','')[:500]}{'...' if len(node.get('content',''))>500 else ''}</div>
                </div>
                """, unsafe_allow_html=True)
                c1, c2 = st.columns([1,3])
                with c1: mx = st.slider("Length", 50, 400, 200, key="sumlen")
                with c2:
                    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
                    if st.button("✨ Generate Summary", type="primary", use_container_width=True):
                        with st.spinner("🧠 AI thinking..."):
                            result, src = ai_summarize(node.get("content",""), max_tokens=mx)
                        st.session_state["summary_result"] = result
                        st.session_state["summary_src"] = src
                        st.rerun()

                if "summary_result" in st.session_state:
                    src_l = {"huggingface":"HF INFERENCE","ollama":"OLLAMA CLOUD","unavailable":"OFFLINE"}
                    src = st.session_state.get("summary_src", "unavailable")
                    st.markdown(f"""
                    <div class="box-gold" style="padding:14px;margin-top:10px">
                        <div style="font-weight:800;color:#eab308;font-size:.7rem;margin-bottom:4px;display:flex;align-items:center;gap:6px;font-family:'JetBrains Mono',monospace">
                            <span>✨</span> SUMMARY <span style="font-size:.55rem;color:#475569;margin-left:auto">{src_l.get(src,src)}</span>
                        </div>
                        <div style="color:#e2e8f0;font-size:.78rem;line-height:1.6">{st.session_state['summary_result']}</div>
                    </div>
                    """, unsafe_allow_html=True)

    with at2:
        nodes = all_nodes()
        if not nodes: st.info("Create nodes first for RAG Q&A.")
        else:
            st.markdown("""
            <div class="box-white" style="padding:12px;margin-bottom:12px">
                <div style="font-weight:700;color:#f1f5f9;font-size:.75rem;margin-bottom:3px;font-family:'JetBrains Mono',monospace;letter-spacing:.04em">💡 RAG Q&A</div>
                <div style="color:#94a3b8;font-size:.65rem;line-height:1.5;font-weight:500">Your question is matched against all knowledge nodes. Relevant content is retrieved and fed to the AI model with your question.</div>
            </div>
            """, unsafe_allow_html=True)

            if "chat" not in st.session_state:
                st.session_state.chat = []
            for msg in st.session_state.chat:
                if msg["role"] == "user":
                    st.markdown(f'<div style="display:flex;justify-content:flex-end"><div class="cu">{msg["content"]}</div></div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div style="display:flex;justify-content:flex-start"><div class="ca">{msg["content"]}</div></div>', unsafe_allow_html=True)

            q = st.text_input("Ask about your knowledge base...", placeholder="e.g., What ML concepts are documented?", key="ragq")
            c1, c2 = st.columns([1, 5])
            with c1:
                if st.button("🔍 Ask", type="primary", use_container_width=True) and q:
                    with st.spinner("🧠 Reasoning..."):
                        ctx = "\n\n---\n\n".join([f"NODE: {n['title']}\nTYPE: {n.get('node_type','note')}\nCONTENT: {n.get('content','')[:600]}" for n in nodes])
                        ans, src = ai_qa(q, ctx)
                    st.session_state.chat.append({"role":"user","content":q})
                    st.session_state.chat.append({"role":"ai","content":ans})
                    st.rerun()
            with c2:
                if st.button("🗑️ Clear", use_container_width=True):
                    st.session_state.chat = []
                    st.rerun()

# ── TAB: SEARCH ───────────────────────────────────────────────────────────
elif active == "Search":
    st.markdown('<div style="font-weight:900;font-size:.92rem;color:#f1f5f9;margin-bottom:3px;letter-spacing:-.01em">🔍 Search Knowledge Base</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#475569;font-size:.65rem;font-weight:600;margin-bottom:14px">Find nodes by title, content, or tags.</div>', unsafe_allow_html=True)

    sq = st.text_input("Search...", placeholder="Type keywords", key="sq")
    if sq:
        res = search_nodes(sq)
        st.markdown(f'<div style="font-weight:700;color:#f1f5f9;margin-bottom:10px;font-size:.82rem">🔎 <span style="color:#eab308">{len(res)}</span> result(s)</div>', unsafe_allow_html=True)
        if not res: st.info("No results. Try different keywords.")
        else:
            el = all_edges()
            for n in res:
                node_card(n, el, full=False)
                st.markdown("<div style='height:3px'></div>", unsafe_allow_html=True)
    else:
        nodes = all_nodes()
        st.markdown(f'<div style="font-weight:600;color:#475569;margin-bottom:10px;font-size:.72rem">All <span style="color:#eab308">{len(nodes)}</span> nodes — type to filter</div>', unsafe_allow_html=True)
        el = all_edges()
        for n in nodes:
            node_card(n, el, full=False)
            st.markdown("<div style='height:3px'></div>", unsafe_allow_html=True)
