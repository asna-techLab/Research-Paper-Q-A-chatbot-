import streamlit as st
import os
import numpy as np

# ── Page config (MUST be first Streamlit call) ─────────────────────────────
st.set_page_config(
    page_title="Research QA Bot",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Syne:wght@400;600;700;800&display=swap');

/* ── Root variables ── */
:root {
    --bg:        #0a0e1a;
    --surface:   #111827;
    --surface2:  #1a2235;
    --border:    #1e2d45;
    --accent:    #00d4ff;
    --accent2:   #7c3aed;
    --green:     #10b981;
    --orange:    #f59e0b;
    --red:       #ef4444;
    --text:      #e2e8f0;
    --muted:     #64748b;
    --radius:    12px;
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}
.stApp { background-color: var(--bg) !important; }

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem 2rem 2rem !important; max-width: 1200px; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] > div { padding: 1.5rem 1rem; }

/* ── Inputs ── */
.stTextInput > div > div > input,
.stTextArea textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.9rem !important;
}
.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, var(--accent2), var(--accent)) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius) !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(0,212,255,0.3) !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: var(--surface2) !important;
    border: 2px dashed var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 1rem !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--accent) !important;
}

/* ── Chat messages ── */
.chat-user {
    display: flex;
    justify-content: flex-end;
    margin: 1rem 0;
    animation: slideInRight 0.3s ease;
}
.chat-bot {
    display: flex;
    justify-content: flex-start;
    margin: 1rem 0;
    animation: slideInLeft 0.3s ease;
}
.bubble-user {
    background: linear-gradient(135deg, var(--accent2), #4f46e5);
    color: white;
    padding: 0.9rem 1.2rem;
    border-radius: 18px 18px 4px 18px;
    max-width: 72%;
    font-size: 0.95rem;
    line-height: 1.6;
    box-shadow: 0 4px 15px rgba(124,58,237,0.3);
}
.bubble-bot {
    background: var(--surface2);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 0.9rem 1.2rem;
    border-radius: 18px 18px 18px 4px;
    max-width: 78%;
    font-size: 0.95rem;
    line-height: 1.7;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
}
.bubble-bot.abstain {
    border-color: var(--orange);
    background: rgba(245,158,11,0.08);
}
.avatar {
    width: 34px; height: 34px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem; flex-shrink: 0;
}
.avatar-user { background: var(--accent2); margin-left: 10px; }
.avatar-bot  { background: var(--surface); border: 1px solid var(--border); margin-right: 10px; }

/* ── Meta badge ── */
.meta-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    padding: 2px 8px;
    border-radius: 20px;
    margin-right: 6px;
    margin-bottom: 6px;
}
.badge-factual     { background: rgba(16,185,129,0.15); color: var(--green);  border: 1px solid rgba(16,185,129,0.3); }
.badge-comparative { background: rgba(0,212,255,0.12);  color: var(--accent); border: 1px solid rgba(0,212,255,0.3); }
.badge-opinion     { background: rgba(124,58,237,0.15); color: #a78bfa;       border: 1px solid rgba(124,58,237,0.3); }
.badge-score       { background: rgba(245,158,11,0.12); color: var(--orange); border: 1px solid rgba(245,158,11,0.3); }

/* ── Status cards ── */
.status-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.status-online  { border-left: 3px solid var(--green); }
.status-warning { border-left: 3px solid var(--orange); }
.status-error   { border-left: 3px solid var(--red); }

/* ── Header ── */
.app-header {
    text-align: center;
    padding: 1.5rem 0 1rem 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1.5rem;
}
.app-title {
    font-size: 2.2rem;
    font-weight: 800;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.5px;
    margin: 0;
}
.app-subtitle {
    color: var(--muted);
    font-size: 0.9rem;
    margin-top: 4px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Animations ── */
@keyframes slideInRight {
    from { opacity:0; transform: translateX(20px); }
    to   { opacity:1; transform: translateX(0); }
}
@keyframes slideInLeft {
    from { opacity:0; transform: translateX(-20px); }
    to   { opacity:1; transform: translateX(0); }
}
@keyframes pulse {
    0%,100% { opacity:1; } 50% { opacity:0.5; }
}
.thinking { animation: pulse 1.2s infinite; color: var(--accent); font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; }

/* ── Scrollable chat area ── */
.chat-container {
    height: 58vh;
    overflow-y: auto;
    padding: 0.5rem 0.5rem 1rem 0.5rem;
    scroll-behavior: smooth;
}
.chat-container::-webkit-scrollbar { width: 4px; }
.chat-container::-webkit-scrollbar-track { background: transparent; }
.chat-container::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ── Lazy imports with error handling ───────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_models():
    try:
        import fitz
        import chromadb
        from sentence_transformers import SentenceTransformer
        from sklearn.tree import DecisionTreeClassifier
        from sklearn.linear_model import LinearRegression
        from sklearn.feature_extraction.text import TfidfVectorizer
        return True, None
    except ImportError as e:
        return False, str(e)

@st.cache_resource(show_spinner=False)
def init_embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")

@st.cache_resource(show_spinner=False)
def init_vectorstore():
    import chromadb
    client = chromadb.PersistentClient(path="./vectorstore")
    collection = client.get_or_create_collection("research_papers")
    return client, collection

@st.cache_resource(show_spinner=False)
def init_ml_models():
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.linear_model import LinearRegression
    from sklearn.feature_extraction.text import TfidfVectorizer

    # ── Question classifier ────────────────────────────────────────────────
    train_questions = [
        "What is the main contribution of this paper?",
        "What does the paper propose?",
        "What method is used?",
        "What dataset was used for evaluation?",
        "What are the results?",
        "Who are the authors?",
        "What problem does this paper solve?",
        "What is the accuracy reported?",
        "What is the conclusion?",
        "Define the term used in section 2.",
        "How does method A compare to method B?",
        "Is this better than previous work?",
        "What is the difference between the two approaches?",
        "How does this compare to the baseline?",
        "Which model performs better?",
        "What are the pros and cons of each method?",
        "How does the proposed model differ from existing ones?",
        "What do the authors think about the results?",
        "Should I use this method?",
        "Is this approach reliable?",
        "What do you think about this paper?",
        "Is this research significant?",
        "What are the limitations according to the authors?",
    ]
    train_labels = ["factual"]*10 + ["comparative"]*7 + ["opinion"]*6

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    X = vectorizer.fit_transform(train_questions)
    clf = DecisionTreeClassifier(max_depth=5, random_state=42)
    clf.fit(X, train_labels)

    # ── Reranker ──────────────────────────────────────────────────────────
    X_r = np.array([
        [0.92,180,1],[0.85,220,3],[0.80,400,2],[0.75,300,5],[0.70,150,8],
        [0.60,500,6],[0.50,350,10],[0.40,600,15],[0.30,250,20],[0.20,700,25],
    ])
    y_r = np.array([0.95,0.88,0.80,0.72,0.65,0.50,0.42,0.28,0.18,0.08])
    reranker = LinearRegression()
    reranker.fit(X_r, y_r)

    return vectorizer, clf, reranker

# ── Core functions ──────────────────────────────────────────────────────────
def classify_question(query, vectorizer, clf):
    X = vectorizer.transform([query])
    return clf.predict(X)[0]

def should_answer(results):
    distances = results["distances"][0]
    docs      = results["documents"][0]
    min_dist  = min(distances)
    n_chunks  = len(docs)
    if n_chunks >= 3 and min_dist < 1.55:
        return True, min_dist
    return False, min_dist

def rerank_chunks(results, reranker):
    docs      = results["documents"][0]
    metas     = results["metadatas"][0]
    distances = results["distances"][0]
    max_d = max(distances) if max(distances) > 0 else 1.0
    min_d = min(distances)
    scored = []
    for doc, meta, dist in zip(docs, metas, distances):
        if max_d - min_d > 0:
            similarity = 1.0 - ((dist - min_d) / (max_d - min_d))
        else:
            similarity = 1.0
        word_count  = len(doc.split())
        page_number = meta.get("page", 1)
        features = np.array([[similarity, word_count, page_number]])
        score    = float(reranker.predict(features)[0])
        score    = max(0.0, min(1.0, score))
        scored.append((score, doc, meta))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored

def ask_question(query, collection, embed_model, vectorizer, clf, reranker):
    import ollama

    # Search
    query_emb = embed_model.encode([query]).tolist()
    results   = collection.query(
        query_embeddings=query_emb,
        n_results=5,
        include=["documents", "metadatas", "distances"]
    )

    # Classify
    q_type = classify_question(query, vectorizer, clf)

    # Should answer?
    answer_ok, min_dist = should_answer(results)
    if not answer_ok:
        return {
            "answer":  "❌ Not enough relevant content was found in the paper to answer this question reliably.",
            "q_type":  q_type,
            "abstain": True,
            "score":   0.0,
            "chunks":  []
        }

    # Rerank
    ranked = rerank_chunks(results, reranker)
    top    = ranked[:5]

    # Cleaner context — no score metadata confusing TinyLlama
    context = "\n\n---\n\n".join([
    f"[Page {meta['page']}]\n{doc[:600]}"  # limit each chunk to 600 chars
    for score, doc, meta in top[:3]        # only top 3 chunks, not 5
    ])

    instructions = {
        "factual":     "Answer directly and factually using only the context provided.",
        "comparative": "Compare and contrast the relevant methods or ideas described in the context.",
        "opinion":     "Report strictly what the authors state or believe. Do not add your own opinion.",
    }

    prompt = f"""You are a research paper assistant. Answer in 3-5 sentences only.
{instructions.get(q_type, instructions['factual'])}
Use ONLY the context below. Do NOT repeat yourself.
If the answer is not in the context, say "Not found in the paper."

CONTEXT:
{context}

QUESTION: {query}

ANSWER (3-5 sentences, no repetition):"""

    response = ollama.chat(
    model="tinyllama",
    messages=[{"role": "user", "content": prompt}],
    options={
        "num_predict": 200,   # max 200 tokens in reply
        "temperature": 0.3,   # lower = more focused, less random
        "stop": ["\n\n\n", "QUESTION:", "CONTEXT:"]  # stop if it starts looping
    }
)

    return {
        "answer":  response['message']['content'],
        "q_type":  q_type,
        "abstain": False,
        "score":   top[0][0] if top else 0.0,
        "chunks":  [(score, meta['page'], meta['paper']) for score, _, meta in top]
    }

def process_pdf(uploaded_file, paper_name, collection, embed_model):
    import fitz, tempfile, os, gc

    # Write to temp file
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".pdf")
    os.close(tmp_fd)  # ✅ Close file descriptor immediately (Windows fix)

    with open(tmp_path, "wb") as f:
        f.write(uploaded_file.read())

    doc = None
    try:
        doc = fitz.open(tmp_path)
        pages = [{"page": i+1, "text": page.get_text()} for i, page in enumerate(doc)]

        chunks = []
        for page in pages:
            words = page["text"].split()
            for i in range(0, len(words), 700):
                chunk = " ".join(words[i:i+800])
                if chunk.strip():
                    chunks.append({"text": chunk, "page": page["page"]})

        texts      = [c["text"] for c in chunks]
        embeddings = embed_model.encode(texts, show_progress_bar=False).tolist()
        ids        = [f"{paper_name}_chunk_{i}" for i in range(len(chunks))]
        metadatas  = [{"page": c["page"], "paper": paper_name} for c in chunks]

        collection.add(documents=texts, embeddings=embeddings, ids=ids, metadatas=metadatas)
        return len(chunks), len(pages)

    finally:
        # ✅ Must close fitz doc before deleting on Windows
        if doc is not None:
            doc.close()
        gc.collect()  # ✅ Force garbage collection to release file handles
        try:
            os.remove(tmp_path)
        except Exception:
            pass  # ✅ Silently ignore if file can't be deleted (already cleaned up)

# ── Session state ───────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "papers_loaded" not in st.session_state:
    st.session_state.papers_loaded = []

# ── Init resources ──────────────────────────────────────────────────────────
ok, err = load_models()
if not ok:
    st.error(f"Missing dependencies: {err}\n\nRun: `pip install pymupdf sentence-transformers chromadb ollama scikit-learn`")
    st.stop()

embed_model          = init_embedding_model()
_, collection        = init_vectorstore()
vectorizer, clf, reranker = init_ml_models()

# ── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding-bottom:1rem; border-bottom:1px solid var(--border); margin-bottom:1rem;'>
        <div style='font-size:2rem;'>🔬</div>
        <div style='font-family:Syne; font-weight:800; font-size:1.1rem; color:var(--accent);'>Research QA Bot</div>
        <div style='font-family:JetBrains Mono; font-size:0.7rem; color:var(--muted);'>ML-Powered · RAG Pipeline</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Status ──
    chunk_count = collection.count()
    if chunk_count > 0:
        st.markdown(f"""
        <div class='status-card status-online'>
            <div style='font-size:0.75rem; color:var(--muted); font-family:JetBrains Mono;'>VECTOR STORE</div>
            <div style='font-weight:700; color:var(--green);'>● Online</div>
            <div style='font-size:0.8rem; color:var(--muted); margin-top:2px;'>{chunk_count} chunks stored</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class='status-card status-warning'>
            <div style='font-size:0.75rem; color:var(--muted); font-family:JetBrains Mono;'>VECTOR STORE</div>
            <div style='font-weight:700; color:var(--orange);'>⚠ Empty</div>
            <div style='font-size:0.8rem; color:var(--muted); margin-top:2px;'>Upload a PDF to begin</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='font-weight:700; margin:1rem 0 0.5rem 0; font-size:0.9rem;'>📄 Upload PDF</div>", unsafe_allow_html=True)

    uploaded = st.file_uploader("", type=["pdf"], label_visibility="collapsed")
    paper_name = st.text_input("Paper name (no spaces)", value="my_paper", placeholder="e.g. attention_2017")

    if st.button("⚡ Process PDF", disabled=uploaded is None):
        if uploaded:
            with st.spinner("Embedding chunks..."):
                try:
                    n_chunks, n_pages = process_pdf(uploaded, paper_name, collection, embed_model)
                    st.session_state.papers_loaded.append(paper_name)
                    st.success(f"✅ {n_pages} pages → {n_chunks} chunks stored!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    if st.button("🗑️ Clear Vector Store"):
        import shutil
        if os.path.exists("./vectorstore"):
            shutil.rmtree("./vectorstore")
        st.session_state.messages = []
        st.session_state.papers_loaded = []
        st.cache_resource.clear()
        st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-weight:700; margin-bottom:0.5rem; font-size:0.9rem;'>🤖 ML Pipeline</div>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-size:0.78rem; color:var(--muted); line-height:2;'>
        🌳 Question Classifier<br>
        📈 Regression Re-ranker<br>
        🚦 Abstain / Answer Tree<br>
        🧠 TinyLlama via Ollama
    </div>
    """, unsafe_allow_html=True)

    if st.button("🧹 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# ── MAIN AREA ───────────────────────────────────────────────────────────────
st.markdown("""
<div class='app-header'>
    <div class='app-title'>Research QA Bot</div>
    <div class='app-subtitle'>Ask anything about your uploaded research papers</div>
</div>
""", unsafe_allow_html=True)

# ── Chat history ─────────────────────────────────────────────────────────────
# ── Chat messages — render each message individually ─────────────────────
if not st.session_state.messages:
    st.markdown("""
    <div style='text-align:center; padding:3rem 1rem; color:#64748b;'>
        <div style='font-size:3rem; margin-bottom:1rem;'>🔬</div>
        <div style='font-size:1rem; font-weight:600; color:#e2e8f0;'>No conversation yet</div>
        <div style='font-size:0.85rem; margin-top:0.5rem;'>Upload a PDF from the sidebar and start asking questions</div>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class='chat-user'>
                <div class='bubble-user'>{msg['content']}</div>
                <div class='avatar avatar-user'>👤</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            badge_class = f"badge-{msg.get('q_type', 'factual')}"
            badges = ""
            if msg.get("q_type"):
                badges += f"<span class='meta-badge {badge_class}'>{msg['q_type'].upper()}</span>"
            if msg.get("score", 0) > 0:
                badges += f"<span class='meta-badge badge-score'>score: {msg['score']:.2f}</span>"
            abstain_class = "abstain" if msg.get("abstain") else ""
            answer_text = msg['content'].replace('\n', '<br>')
            st.markdown(f"""
            <div class='chat-bot'>
                <div class='avatar avatar-bot'>🔬</div>
                <div class='bubble-bot {abstain_class}'>
                    {f"<div style='margin-bottom:6px;'>{badges}</div>" if badges else ""}
                    {answer_text}
                </div>
            </div>
            """, unsafe_allow_html=True)

# Auto-scroll script
st.markdown("""
<script>
    const chatBox = document.getElementById('chat-box');
    if (chatBox) chatBox.scrollTop = chatBox.scrollHeight;
</script>
""", unsafe_allow_html=True)

# ── Input area ───────────────────────────────────────────────────────────────
st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
col1, col2 = st.columns([5, 1])
with col1:
    user_input = st.text_input(
        "", placeholder="Ask a question about your research paper...",
        label_visibility="collapsed", key="user_input"
    )
with col2:
    send = st.button("Send →")

if (send or user_input) and user_input.strip():
    if collection.count() == 0:
        st.warning("⚠️ No PDF loaded yet. Please upload a PDF from the sidebar first.")
    else:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.spinner(""):
            st.markdown("<div class='thinking'>⟳ Thinking...</div>", unsafe_allow_html=True)
            try:
                result = ask_question(user_input, collection, embed_model, vectorizer, clf, reranker)
                st.session_state.messages.append({
                    "role":    "assistant",
                    "content": result["answer"],
                    "q_type":  result["q_type"],
                    "abstain": result["abstain"],
                    "score":   result["score"],
                })
            except Exception as e:
                st.session_state.messages.append({
                    "role":    "assistant",
                    "content": f"⚠️ Error: {str(e)}\n\nMake sure Ollama is running with TinyLlama: `ollama run tinyllama`",
                    "q_type":  "factual",
                    "abstain": False,
                    "score":   0.0,
                })
        st.rerun()