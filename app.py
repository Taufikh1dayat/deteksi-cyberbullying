import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import pickle
import os
import json
import hashlib
import requests
import time
import html
from pathlib import Path

# ── 🔄 MULTI-PLATFORM SCRAPER (HOT RELOAD) ───────────────────────────────────
import importlib
import scrapers
import scrapers.config
import scrapers.tiktok
import scrapers.twitter
import scrapers.instagram
import scrapers.manager

importlib.reload(scrapers.config)
importlib.reload(scrapers.tiktok)
importlib.reload(scrapers.twitter)
importlib.reload(scrapers.instagram)
importlib.reload(scrapers.manager)
importlib.reload(scrapers)

from scrapers import scrape_data

# ── 🧼 IMPORT PREPROCESSOR ──────────────────────────────────────────────────
try:
    from preprocessor import cuci_teks_super as clean_text
except ImportError:
    def clean_text(text):
        return str(text).lower()

# ── ⚙️ KONFIGURASI HALAMAN STREAMLIT ──────────────────────────────────────────
st.set_page_config(
    page_title="CyberShield — Deteksi Cyberbullying Real-Time",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── 🎨 MODERN DESIGN SYSTEM (ZINC / LINEAR-INSPIRED) ─────────────────────────
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">

<style>
:root {
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --bg-canvas: #09090b;
  --bg-surface: #111115;
  --bg-elevated: #18181b;
  --border-subtle: rgba(255, 255, 255, 0.08);
  --border-hover: rgba(255, 255, 255, 0.16);
  --text-primary: #fafafa;
  --text-secondary: #a1a1aa;
  --text-muted: #71717a;
  --accent-cyan: #38bdf8;
  --accent-amber: #fbbf24;
  --accent-rose: #f43f5e;
  --accent-emerald: #10b981;
}

html, body, [class*="css"] {
  font-family: var(--font-sans) !important;
  color: var(--text-primary);
}

/* Layout & Chrome Cleanup */
.block-container {
  padding-top: 1.5rem !important;
  padding-bottom: 2.5rem !important;
  padding-left: 2.25rem !important;
  padding-right: 2.25rem !important;
  max-width: 1440px !important;
}

header[data-testid="stHeader"] {
  background: transparent !important;
  height: 2.5rem !important;
}

/* Sidebar Polish */
section[data-testid="stSidebar"] {
  background-color: #0d0d11 !important;
  border-right: 1px solid var(--border-subtle) !important;
}

section[data-testid="stSidebar"] .block-container {
  padding-top: 1.25rem !important;
  padding-left: 1.25rem !important;
  padding-right: 1.25rem !important;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-bottom: 14px;
  margin-bottom: 14px;
  border-bottom: 1px solid var(--border-subtle);
}

.sidebar-brand-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: rgba(56, 189, 248, 0.12);
  border: 1px solid rgba(56, 189, 248, 0.28);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--accent-cyan);
}

.sidebar-section-label {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
  margin: 14px 0 8px 0;
}

/* Top Navbar / Header */
.cs-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 12px;
  padding-bottom: 16px;
  margin-bottom: 20px;
  border-bottom: 1px solid var(--border-subtle);
}

.cs-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.cs-title {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--text-primary);
  margin: 0;
}

.cs-version-tag {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.06);
  color: var(--text-secondary);
  border: 1px solid var(--border-subtle);
}

.cs-subtitle {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 4px 0 0 0;
}

/* Status & Metric Pills */
.cs-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 9999px;
  font-size: 11px;
  font-weight: 500;
  font-family: var(--font-mono);
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--text-secondary);
}

.cs-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  display: inline-block;
}
.dot-cyan { background: var(--accent-cyan); box-shadow: 0 0 8px rgba(56, 189, 248, 0.6); }
.dot-amber { background: var(--accent-amber); box-shadow: 0 0 8px rgba(251, 191, 36, 0.6); }
.dot-emerald { background: var(--accent-emerald); box-shadow: 0 0 8px rgba(16, 185, 129, 0.6); }
.dot-rose { background: var(--accent-rose); box-shadow: 0 0 8px rgba(244, 63, 94, 0.6); }

.cs-pill-cyan { background: rgba(56, 189, 248, 0.08); color: #7dd3fc; border-color: rgba(56, 189, 248, 0.25); }
.cs-pill-amber { background: rgba(251, 191, 36, 0.08); color: #fcd34d; border-color: rgba(251, 191, 36, 0.25); }
.cs-pill-emerald { background: rgba(16, 185, 129, 0.08); color: #6ee7b7; border-color: rgba(16, 185, 129, 0.25); }
.cs-pill-rose { background: rgba(244, 63, 94, 0.08); color: #fda4af; border-color: rgba(244, 63, 94, 0.25); }

/* Clean Surface Cards */
.cs-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 18px 20px;
  margin-bottom: 14px;
  transition: border-color 0.2s ease;
}

.cs-card:hover {
  border-color: var(--border-hover);
}

.cs-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.cs-card-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 8px;
}

/* KPI Metric Cards */
.cs-kpi {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 16px 18px;
  transition: border-color 0.2s ease, transform 0.15s ease;
}

.cs-kpi:hover {
  border-color: var(--border-hover);
}

.cs-kpi-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.cs-kpi-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
}

.cs-kpi-val {
  font-family: var(--font-mono);
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--text-primary);
  line-height: 1.2;
}

.cs-kpi-sub {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 4px;
  font-family: var(--font-mono);
}

/* Toxicity Distribution Bar */
.cs-dist-wrap {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 14px 18px;
  margin: 14px 0 18px 0;
}

.cs-dist-track {
  display: flex;
  height: 8px;
  border-radius: 9999px;
  overflow: hidden;
  background: var(--bg-elevated);
  margin-top: 8px;
  gap: 2px;
}

.cs-dist-safe { background: var(--accent-emerald); border-radius: 9999px 0 0 9999px; }
.cs-dist-toxic { background: var(--accent-rose); border-radius: 0 9999px 9999px 0; }

/* Modern Segmented Tabs Override */
.stTabs [data-baseweb="tab-list"] {
  gap: 4px;
  background-color: var(--bg-surface);
  padding: 4px;
  border-radius: 10px;
  border: 1px solid var(--border-subtle);
  margin-bottom: 14px;
}

.stTabs [data-baseweb="tab"] {
  height: 36px;
  padding: 0 16px;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  background-color: transparent;
  border: none !important;
}

.stTabs [aria-selected="true"] {
  background-color: var(--bg-elevated) !important;
  color: var(--text-primary) !important;
  font-weight: 600 !important;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.4);
}

.stTabs [data-baseweb="tab-highlight"] {
  display: none !important;
}

/* Primary Button Polish */
.stButton > button[kind="primary"] {
  background: linear-gradient(180deg, #38bdf8 0%, #0284c7 100%) !important;
  color: #09090b !important;
  font-weight: 600 !important;
  border: none !important;
  border-radius: 8px !important;
  padding: 0.55rem 1rem !important;
  transition: opacity 0.15s ease !important;
}

.stButton > button[kind="primary"]:hover {
  opacity: 0.92 !important;
}

/* Forensic Text Highlighter */
.cs-highlight-box {
  background: #0c0c0f;
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  padding: 16px;
  line-height: 2.05;
  min-height: 155px;
  color: #d4d4d8;
  font-size: 13.5px;
}

.cs-token {
  display: inline-block;
  padding: 1px 7px;
  margin: 2px 2px;
  border-radius: 5px;
  font-weight: 600;
  font-size: 12.5px;
  font-family: var(--font-mono);
}

.cs-token-toxic {
  background: rgba(244, 63, 94, 0.14);
  border: 1px solid rgba(244, 63, 94, 0.4);
  color: #fda4af;
}

.cs-token-safe {
  background: rgba(16, 185, 129, 0.14);
  border: 1px solid rgba(16, 185, 129, 0.4);
  color: #6ee7b7;
}

/* AI Forensic Narrative Card */
.cs-ai-card {
  background: linear-gradient(180deg, rgba(56, 189, 248, 0.04) 0%, var(--bg-surface) 100%);
  border: 1px solid rgba(56, 189, 248, 0.22);
  border-radius: 12px;
  padding: 18px 20px;
  margin-top: 14px;
}

.cs-ai-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border-subtle);
}

.cs-ai-title {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--accent-cyan);
  display: flex;
  align-items: center;
  gap: 7px;
}

.cs-ai-body {
  font-size: 14px;
  line-height: 1.7;
  color: #e4e4e7;
  margin: 0;
}

/* Mini Sub-KPI Grid inside Model Comparison */
.cs-subgrid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-top: 10px;
}

.cs-subbox {
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 10px 8px;
  text-align: center;
}

.cs-sublabel {
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-muted);
  margin-bottom: 4px;
}

.cs-subval {
  font-family: var(--font-mono);
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

/* Empty State Step Cards */
.cs-step-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-top: 14px;
}

.cs-step-item {
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  padding: 14px;
}

.cs-step-num {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  color: var(--accent-cyan);
  margin-bottom: 6px;
}

.cs-step-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.cs-step-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)

# ── 🎨 INLINE SVG ICONS (CRISP, NO EMOJI CLUTTER) ────────────────────────────
ICON_SHIELD = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
ICON_SPARKLES = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>'
ICON_ACTIVITY = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>'
ICON_CPU = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/></svg>'

# ── 💾 DYNAMIC CACHE & OPENROUTER CONFIGURATION ──────────────────────────────
CACHE_FILE = Path("ai_cache.json")

OPENROUTER_API_KEY = ""
try:
    if hasattr(st, "secrets") and "OPENROUTER_API_KEY" in st.secrets:
        OPENROUTER_API_KEY = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    pass

if not OPENROUTER_API_KEY:
    _sec_file = Path(__file__).resolve().parent / ".streamlit" / "secrets.toml"
    if _sec_file.exists():
        try:
            import tomllib
            with open(_sec_file, "rb") as _f:
                _sec_data = tomllib.load(_f)
                OPENROUTER_API_KEY = _sec_data.get("OPENROUTER_API_KEY", "")
        except Exception:
            pass

if not OPENROUTER_API_KEY:
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

MODEL_NAME = "openrouter/free"
FALLBACK_MODEL = "inclusionai/ling-3.2-flash:free"

def muat_cache_disk_lokal() -> dict:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}

def simpan_cache_disk_lokal(cache_data: dict):
    try:
        CACHE_FILE.write_text(json.dumps(cache_data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass

def buat_kunci_cache_lokal(tweet: str, model: str, prompt: str) -> str:
    gabungan = f"{model}::{tweet}::{prompt}"
    return hashlib.sha256(gabungan.encode("utf-8")).hexdigest()

def ambil_narasi_openrouter_live(prompt: str) -> str:
    if not OPENROUTER_API_KEY or "GANTI_DENGAN" in OPENROUTER_API_KEY:
        raise ValueError("API Key OpenRouter belum dikonfigurasi di secrets.toml")

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "CyberShield Live Hybrid"
    }

    daftar_model = [MODEL_NAME, FALLBACK_MODEL]
    last_status = None

    for model_target in daftar_model:
        try:
            payload = {
                "model": model_target,
                "messages": [{"role": "user", "content": prompt}]
            }
            response = requests.post(url, headers=headers, json=payload, timeout=15)
            if response.status_code == 200:
                data = response.json()
                return data['choices'][0]['message']['content'].strip()
            else:
                last_status = response.status_code
        except Exception:
            continue

    raise RuntimeError(f"Server Cloud Error (Code: {last_status})")

# ── 📦 UNPICKLE ML COMPONENTS ────────────────────────────────────────────────
@st.cache_resource
def load_ml_components():
    try:
        with open('tfidf_vectorizer.pkl', 'rb') as f:
            vectorizer = pickle.load(f)
        with open('model_svm.pkl', 'rb') as f:
            model_svm = pickle.load(f)
        with open('model_nb.pkl', 'rb') as f:
            model_nb = pickle.load(f)
        return vectorizer, model_svm, model_nb
    except Exception:
        import joblib
        vectorizer = joblib.load('tfidf_vectorizer.pkl')
        model_svm = joblib.load('model_svm.pkl')
        model_nb = joblib.load('model_nb.pkl')
        return vectorizer, model_svm, model_nb

try:
    vectorizer, model_svm, model_nb = load_ml_components()
    model_ready = True
except Exception as e:
    st.error(f"Gagal memuat model .pkl: {e}")
    model_ready = False

@st.cache_resource
def get_lime_explainer():
    from lime.lime_text import LimeTextExplainer
    return LimeTextExplainer(class_names=['Aman', 'Cyberbullying'])

# ── 🛠️ ENGINE FALLBACK LOKAL ─────────────────────────────────────────────────
def buat_analisis_forensik_lokal(label, bobot_list):
    try:
        kata_top = [f"'{item[0]}'" for item in bobot_list[:2]]
        kata_str = " dan ".join(kata_top)
    except Exception:
        kata_str = "fitur kata dominan"

    return f"Berdasarkan analisis Linguistik Forensik, konstruksi semantik konten ini secara signifikan dipengaruhi oleh kemunculan kata kunci seperti {kata_str}. Pola interaksi antar kata tersebut membentuk bobot kontekstual ekstrem yang menjustifikasi keputusan model ke dalam kelompok [{label}]."

# ── 💾 SESSION STATE ─────────────────────────────────────────────────────────
if 'df_master' not in st.session_state:
    st.session_state.df_master = None
if 'benchmark_data' not in st.session_state:
    st.session_state.benchmark_data = None
if 'selected_row_idx' not in st.session_state:
    st.session_state.selected_row_idx = None

# ── 🌟 TOP HEADER ────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="cs-header">
  <div>
    <div class="cs-title-row">
      <span style="color: #38bdf8; display:flex; align-items:center;">{ICON_SHIELD}</span>
      <h1 class="cs-title">CyberShield</h1>
      <span class="cs-version-tag">v2.0 · LIVE</span>
    </div>
    <p class="cs-subtitle">Deteksi Cyberbullying Real-Time · Komparasi SVM vs Naïve Bayes · Explainable AI (LIME)</p>
  </div>
  <div style="display: flex; gap: 8px; flex-wrap: wrap;">
    <span class="cs-pill cs-pill-cyan"><span class="cs-dot dot-cyan"></span>SVM 86.75%</span>
    <span class="cs-pill cs-pill-amber"><span class="cs-dot dot-amber"></span>NB 84.62%</span>
    <span class="cs-pill cs-pill-emerald"><span class="cs-dot dot-emerald"></span>11.897 TF-IDF</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── 🔍 SIDEBAR PARAMETER ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-brand">
      <div class="sidebar-brand-icon">{ICON_SHIELD}</div>
      <div>
        <div style="font-size: 14px; font-weight: 700; color: #fafafa; line-height: 1.2;">CyberShield</div>
        <div style="font-size: 11px; color: #71717a;">NLP Forensic Engine</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-label">Sumber Data</div>', unsafe_allow_html=True)
    platform_pilihan = st.selectbox(
        "Platform",
        ["Twitter / X", "TikTok", "Instagram"],
        label_visibility="collapsed"
    )

    st.markdown('<div class="sidebar-section-label">Target Scraping</div>', unsafe_allow_html=True)
    if platform_pilihan == "Twitter / X":
        input_target = st.text_input(
            "Kata Kunci",
            value="Prabowo",
            placeholder="Contoh: Prabowo, timnas...",
            help="Cari tweet terbaru berdasarkan kata kunci"
        )
        slider_label = "Jumlah Tweet"
    elif platform_pilihan == "TikTok":
        input_target = st.text_input(
            "Kata Kunci atau URL Video",
            value="Prabowo",
            placeholder="Kata kunci atau link video TikTok",
            help="Bisa kata kunci pencarian umum atau link spesifik video TikTok"
        )
        slider_label = "Jumlah Data"
    else:
        input_target = st.text_input(
            "URL Postingan / Reels",
            placeholder="https://www.instagram.com/p/...",
            help="Masukkan tautan postingan atau Reels Instagram yang ingin dianalisis komentarnya"
        )
        slider_label = "Jumlah Komentar"

    jumlah_data = st.slider(slider_label, min_value=5, max_value=50, value=10, step=5)
    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    tombol_scrape = st.button("Tarik & Analisis Data", width="stretch", type="primary")

    st.markdown('<div class="sidebar-section-label" style="margin-top: 24px;">Status Pipeline</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-size: 12px; color: #a1a1aa; display: flex; flex-direction: column; gap: 6px; background: #111115; padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.06);">
      <div style="display: flex; justify-content: space-between;">
        <span>Model ML</span>
        <span style="color: {'#10b981' if model_ready else '#f43f5e'}; font-family: var(--font-mono); font-size: 11px;">{'Ready' if model_ready else 'Error'}</span>
      </div>
      <div style="display: flex; justify-content: space-between;">
        <span>XAI Explainer</span>
        <span style="color: #38bdf8; font-family: var(--font-mono); font-size: 11px;">LIME Text</span>
      </div>
      <div style="display: flex; justify-content: space-between;">
        <span>LLM Engine</span>
        <span style="color: #a1a1aa; font-family: var(--font-mono); font-size: 11px;">OpenRouter</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── 🚀 LOGIKA SCRAPING & PREDIKSI ─────────────────────────────────────────────
if tombol_scrape:
    if not input_target.strip():
        st.warning("Masukkan kata kunci atau URL terlebih dahulu.")
    else:
        with st.status(f"Menarik data dari {platform_pilihan}...", expanded=True) as status:
            st.write(f"Menghubungi cloud actor Apify untuk target: **'{input_target}'**...")
            df_raw = scrape_data(platform=platform_pilihan, target=input_target, max_results=jumlah_data)

            if not df_raw.empty:
                st.write(f"Berhasil memanen **{len(df_raw)}** data. Menjalankan pipeline NLP & inferensi...")
                if model_ready:
                    t_prep_start = time.perf_counter()
                    df_raw['cleaned_text'] = df_raw['text'].apply(clean_text)
                    tfidf_matrix = vectorizer.transform(df_raw['cleaned_text'])
                    t_prep = (time.perf_counter() - t_prep_start) * 1000

                    t_svm_start = time.perf_counter()
                    df_raw['prediksi_svm'] = model_svm.predict(tfidf_matrix)
                    t_svm = (time.perf_counter() - t_svm_start) * 1000

                    t_nb_start = time.perf_counter()
                    df_raw['prediksi_nb'] = model_nb.predict(tfidf_matrix)
                    t_nb = (time.perf_counter() - t_nb_start) * 1000

                    st.session_state.benchmark_data = {
                        'n_tweets': len(df_raw),
                        't_prep': t_prep,
                        't_svm': t_svm,
                        't_nb': t_nb,
                        'avg_svm': t_svm / len(df_raw) if len(df_raw) > 0 else 0,
                        'avg_nb': t_nb / len(df_raw) if len(df_raw) > 0 else 0,
                        'speedup': (t_svm / t_nb) if t_nb > 0 else 1.0
                    }

                st.session_state.df_master = df_raw
                st.session_state.selected_row_idx = df_raw.index[0]
                status.update(label=f"Selesai — {len(df_raw)} data berhasil dianalisis.", state="complete")
            else:
                status.update(label="Gagal memanen data. Periksa token atau target pencarian.", state="error")

# ── 🖥️ RENDER HASIL & ANALISIS ────────────────────────────────────────────────
if st.session_state.df_master is not None:
    df_hasil = st.session_state.df_master
    n_total = len(df_hasil)

    n_toxic_svm = int((df_hasil['prediksi_svm'] == 1).sum()) if 'prediksi_svm' in df_hasil.columns else 0
    n_safe_svm = n_total - n_toxic_svm
    pct_toxic_svm = (n_toxic_svm / n_total * 100) if n_total > 0 else 0
    pct_safe_svm = 100 - pct_toxic_svm

    n_toxic_nb = int((df_hasil['prediksi_nb'] == 1).sum()) if 'prediksi_nb' in df_hasil.columns else 0
    n_agree = int((df_hasil['prediksi_svm'] == df_hasil['prediksi_nb']).sum()) if ('prediksi_svm' in df_hasil.columns and 'prediksi_nb' in df_hasil.columns) else n_total
    pct_agree = (n_agree / n_total * 100) if n_total > 0 else 0

    # KPI Summary Row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="cs-kpi">
          <div class="cs-kpi-top">
            <span class="cs-kpi-label">Total Data</span>
            <span class="cs-dot dot-cyan"></span>
          </div>
          <div class="cs-kpi-val">{n_total}</div>
          <div class="cs-kpi-sub">Sampel teranalisis</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="cs-kpi">
          <div class="cs-kpi-top">
            <span class="cs-kpi-label">Cyberbullying (SVM)</span>
            <span class="cs-dot dot-rose"></span>
          </div>
          <div class="cs-kpi-val" style="color: #f43f5e;">{n_toxic_svm}</div>
          <div class="cs-kpi-sub">{pct_toxic_svm:.1f}% dari total</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="cs-kpi">
          <div class="cs-kpi-top">
            <span class="cs-kpi-label">Konten Aman (SVM)</span>
            <span class="cs-dot dot-emerald"></span>
          </div>
          <div class="cs-kpi-val" style="color: #10b981;">{n_safe_svm}</div>
          <div class="cs-kpi-sub">{pct_safe_svm:.1f}% dari total</div>
        </div>
        """, unsafe_allow_html=True)
    with k4:
        speedup_val = st.session_state.benchmark_data['speedup'] if st.session_state.benchmark_data else 1.0
        st.markdown(f"""
        <div class="cs-kpi">
          <div class="cs-kpi-top">
            <span class="cs-kpi-label">Konsensus SVM & NB</span>
            <span class="cs-dot dot-amber"></span>
          </div>
          <div class="cs-kpi-val" style="color: #fbbf24;">{pct_agree:.0f}%</div>
          <div class="cs-kpi-sub">NB {speedup_val:.1f}x lebih cepat</div>
        </div>
        """, unsafe_allow_html=True)

    # Toxicity Distribution Bar
    st.markdown(f"""
    <div class="cs-dist-wrap">
      <div style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #a1a1aa;">
        <span>Distribusi Toksisitas Konten (Baseline SVM)</span>
        <span style="font-family: var(--font-mono); font-size: 11px;">
          <span style="color: #10b981;">{pct_safe_svm:.1f}% Aman</span> &nbsp;·&nbsp; <span style="color: #f43f5e;">{pct_toxic_svm:.1f}% Cyberbullying</span>
        </span>
      </div>
      <div class="cs-dist-track">
        <div class="cs-dist-safe" style="width: {pct_safe_svm}%;"></div>
        <div class="cs-dist-toxic" style="width: {pct_toxic_svm}%;"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── 📑 MODERN TABS ────────────────────────────────────────────────────────
    tab_tabel, tab_xai, tab_benchmark = st.tabs([
        "Data & Klasifikasi",
        "Forensik XAI & AI",
        "Benchmark & Metrik"
    ])

    # ── TAB 1: TABEL HASIL + GRAFIK KOMPARASI ─────────────────────────────────
    with tab_tabel:
        col_filter, col_info = st.columns([6, 4])
        with col_filter:
            filter_label = st.radio(
                "Filter Label",
                ["Semua", "Cyberbullying", "Aman", "Selisih SVM vs NB"],
                horizontal=True,
                label_visibility="collapsed"
            )

        df_filtered = df_hasil.copy()
        if model_ready:
            if filter_label == "Cyberbullying":
                df_filtered = df_filtered[(df_filtered['prediksi_svm'] == 1) | (df_filtered['prediksi_nb'] == 1)]
            elif filter_label == "Aman":
                df_filtered = df_filtered[(df_filtered['prediksi_svm'] == 0) & (df_filtered['prediksi_nb'] == 0)]
            elif filter_label == "Selisih SVM vs NB":
                df_filtered = df_filtered[df_filtered['prediksi_svm'] != df_filtered['prediksi_nb']]

        with col_info:
            st.markdown(
                f"<div style='text-align: right; font-size: 12px; color: #71717a; padding-top: 6px;'>Menampilkan <b style='color:#e4e4e7;'>{len(df_filtered)}</b> dari {n_total} baris</div>",
                unsafe_allow_html=True
            )

        kolom_tampilan = (['platform'] if 'platform' in df_filtered.columns else []) + ['username', 'created_at', 'text']
        if model_ready:
            kolom_tampilan += ['prediksi_svm', 'prediksi_nb']

        df_display = df_filtered[kolom_tampilan].copy()
        if model_ready:
            df_display['prediksi_svm'] = df_display['prediksi_svm'].map({0: "Aman", 1: "Cyberbullying"})
            df_display['prediksi_nb'] = df_display['prediksi_nb'].map({0: "Aman", 1: "Cyberbullying"})

        st.dataframe(
            df_display,
            width="stretch",
            height=380,
            column_config={
                "platform": st.column_config.TextColumn("Platform", width="small"),
                "username": st.column_config.TextColumn("Akun", width="small"),
                "created_at": st.column_config.TextColumn("Waktu", width="small"),
                "text": st.column_config.TextColumn("Konten Teks", width="large"),
                "prediksi_svm": st.column_config.TextColumn("SVM", width="small"),
                "prediksi_nb": st.column_config.TextColumn("Naïve Bayes", width="small"),
            },
            hide_index=True
        )

        if model_ready:
            fig_cmp = go.Figure(data=[
                go.Bar(
                    name='Aman',
                    x=['SVM', 'Naïve Bayes'],
                    y=[n_safe_svm, n_total - n_toxic_nb],
                    marker_color='#10b981',
                    text=[n_safe_svm, n_total - n_toxic_nb],
                    textposition='auto',
                ),
                go.Bar(
                    name='Cyberbullying',
                    x=['SVM', 'Naïve Bayes'],
                    y=[n_toxic_svm, n_toxic_nb],
                    marker_color='#f43f5e',
                    text=[n_toxic_svm, n_toxic_nb],
                    textposition='auto',
                )
            ])
            fig_cmp.update_layout(
                title=dict(text="Komparasi Prediksi SVM vs Naïve Bayes", font=dict(size=13, color="#fafafa", family="Inter")),
                barmode='group',
                paper_bgcolor='rgba(17,17,21,1)',
                plot_bgcolor='rgba(17,17,21,1)',
                font=dict(color='#a1a1aa', family='Inter', size=11),
                height=240,
                margin=dict(l=16, r=16, t=44, b=24),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11)),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.06)', zeroline=False)
            )
            st.plotly_chart(fig_cmp, width="stretch", config={'displayModeBar': False})

    # ── TAB 2: XAI & AI NARRATIVE ─────────────────────────────────────────────
    with tab_xai:
        if not model_ready:
            st.warning("Model ML belum siap untuk analisis XAI.")
        else:
            default_idx = st.session_state.selected_row_idx
            index_list = list(df_hasil.index)
            default_pos = index_list.index(default_idx) if default_idx in index_list else 0

            col_sel, col_algo = st.columns([6, 4])
            with col_sel:
                pilihan_indeks = st.selectbox(
                    "Sampel Data Terpilih",
                    options=index_list,
                    index=default_pos,
                    format_func=lambda idx: f"#{idx} · @{df_hasil.loc[idx, 'username']} — {str(df_hasil.loc[idx, 'text'])[:68]}..."
                )
                st.session_state.selected_row_idx = pilihan_indeks

            with col_algo:
                pilihan_model = st.radio(
                    "Algoritma Inspeksi",
                    ["Support Vector Machine (SVM)", "Multinomial Naïve Bayes"],
                    horizontal=True
                )

            if pilihan_indeks is not None:
                teks_target = str(df_hasil.loc[pilihan_indeks, 'text'])
                if 'xai_cache' not in st.session_state:
                    st.session_state.xai_cache = {}

                xai_key = f"{pilihan_model}::{teks_target}"
                col_btn, col_preview = st.columns([3, 7])
                with col_btn:
                    jalankan_xai = st.button("Jalankan Bedah XAI & AI", type="primary", width="stretch")
                with col_preview:
                    st.markdown(
                        f"<div style='font-size:12px; color:#a1a1aa; padding-top:8px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;'>Target: <span style='color:#e4e4e7;'>{html.escape(teks_target[:95])}</span></div>",
                        unsafe_allow_html=True
                    )

                if jalankan_xai:
                    explainer = get_lime_explainer()
                    if "SVM" in pilihan_model:
                        def predict_proba_fn(texts):
                            cleaned = [clean_text(t) for t in texts]
                            matrix = vectorizer.transform(cleaned)
                            return model_svm.predict_proba(matrix)
                        spinner_msg = "Membedah sensitivitas fitur pada SVM dengan LIME..."
                    else:
                        def predict_proba_fn(texts):
                            cleaned = [clean_text(t) for t in texts]
                            matrix = vectorizer.transform(cleaned)
                            return model_nb.predict_proba(matrix)
                        spinner_msg = "Membedah sensitivitas fitur pada Naïve Bayes dengan LIME..."

                    with st.spinner(spinner_msg):
                        exp_model = explainer.explain_instance(teks_target, predict_proba_fn, num_features=5)
                        bobot_features = exp_model.as_list()
                        probabilitas = predict_proba_fn([teks_target])[0]
                        prob_aman, prob_cyber = float(probabilitas[0]), float(probabilitas[1])

                    st.session_state.xai_cache[xai_key] = {
                        "bobot_features": bobot_features,
                        "prob_aman": prob_aman,
                        "prob_cyber": prob_cyber,
                    }

                if xai_key not in st.session_state.xai_cache:
                    st.markdown("""
                    <div class="cs-card" style="margin-top: 12px; text-align: center; padding: 28px;">
                      <div style="font-size: 13px; color: #a1a1aa;">Pilih sampel teks dan algoritma di atas, lalu klik <b style="color:#38bdf8;">Jalankan Bedah XAI & AI</b> untuk menghitung bobot kata LIME dan telaah forensik AI.</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    cached_xai = st.session_state.xai_cache[xai_key]
                    bobot_features = cached_xai["bobot_features"]
                    prob_aman = cached_xai["prob_aman"]
                    prob_cyber = cached_xai["prob_cyber"]
                    label_prediksi = "Cyberbullying" if prob_cyber > prob_aman else "Aman"

                    # Probability Cards
                    col_p1, col_p2 = st.columns(2)
                    with col_p1:
                        st.markdown(f"""
                        <div class="cs-kpi" style="padding: 14px 16px;">
                          <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span class="cs-kpi-label">Probabilitas Aman</span>
                            <span style="font-family:var(--font-mono); font-size:18px; font-weight:700; color:#10b981;">{prob_aman*100:.2f}%</span>
                          </div>
                          <div style="height: 6px; background: #18181b; border-radius: 9999px; overflow: hidden; margin-top: 10px;">
                            <div style="height: 100%; width: {prob_aman*100}%; background: #10b981; border-radius: 9999px;"></div>
                          </div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col_p2:
                        st.markdown(f"""
                        <div class="cs-kpi" style="padding: 14px 16px;">
                          <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span class="cs-kpi-label">Probabilitas Cyberbullying</span>
                            <span style="font-family:var(--font-mono); font-size:18px; font-weight:700; color:#f43f5e;">{prob_cyber*100:.2f}%</span>
                          </div>
                          <div style="height: 6px; background: #18181b; border-radius: 9999px; overflow: hidden; margin-top: 10px;">
                            <div style="height: 100%; width: {prob_cyber*100}%; background: #f43f5e; border-radius: 9999px;"></div>
                          </div>
                        </div>
                        """, unsafe_allow_html=True)

                    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

                    # LIME Diverging Chart + Forensic Text Highlighter
                    col_grafik, col_teks = st.columns([5, 5])

                    with col_grafik:
                        if bobot_features:
                            sorted_feats = sorted(bobot_features, key=lambda x: abs(x[1]))
                            words_y = [k for k, _ in sorted_feats]
                            weights_x = [b for _, b in sorted_feats]
                            colors_bar = ['#f43f5e' if b > 0 else '#10b981' for b in weights_x]

                            fig_lime = go.Figure(go.Bar(
                                x=weights_x,
                                y=words_y,
                                orientation='h',
                                marker=dict(color=colors_bar, line=dict(width=0)),
                                text=[f"{w:+.3f}" for w in weights_x],
                                textposition='auto',
                                textfont=dict(family='JetBrains Mono', size=11, color='#fafafa')
                            ))
                            fig_lime.update_layout(
                                title=dict(text="Kontribusi Kata Kunci (Bobot LIME)", font=dict(size=13, color="#fafafa", family="Inter")),
                                paper_bgcolor='rgba(17,17,21,1)',
                                plot_bgcolor='rgba(17,17,21,1)',
                                font=dict(color='#a1a1aa', family='Inter', size=12),
                                height=240,
                                margin=dict(l=12, r=16, t=40, b=16),
                                xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.06)', zeroline=True, zerolinecolor='rgba(255,255,255,0.2)'),
                                yaxis=dict(showgrid=False)
                            )
                            st.plotly_chart(fig_lime, width="stretch", config={'displayModeBar': False})

                    with col_teks:
                        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #fafafa; margin-bottom: 8px;'>Penyorotan Konteks Kalimat</div>", unsafe_allow_html=True)
                        words = teks_target.split()
                        highlighted_html = ""
                        feature_dict = {k.lower(): b for k, b in bobot_features}

                        for word in words:
                            clean_word = word.strip(".,;:!?\"'()[]{}—-_").lower()
                            safe_word = html.escape(word)
                            if clean_word in feature_dict:
                                w = feature_dict[clean_word]
                                cls = "cs-token-toxic" if w > 0 else "cs-token-safe"
                                highlighted_html += f'<span class="cs-token {cls}">{safe_word}</span> '
                            else:
                                highlighted_html += f'<span style="color: #d4d4d8; margin: 0 2px;">{safe_word}</span> '

                        st.markdown(f"""
                        <div class="cs-highlight-box">
                          {highlighted_html}
                        </div>
                        <div style="display:flex; gap:14px; font-size:11px; color:#71717a; margin-top:8px;">
                          <span><span class="cs-dot dot-rose" style="margin-right:5px;"></span>Mendorong Cyberbullying</span>
                          <span><span class="cs-dot dot-emerald" style="margin-right:5px;"></span>Mendorong Konten Aman</span>
                        </div>
                        """, unsafe_allow_html=True)

                    # AI Narrative Layer
                    str_bobot = ", ".join([f"'{k}' ({b:+.4f})" for k, b in bobot_features])
                    prompt_skenario = f"""
                    Teks Cuitan Konten: "{teks_target}"
                    Model Klasifikasi: {pilihan_model}
                    Hasil Prediksi Akhir: [{label_prediksi}]
                    Nilai Key-Features LIME: {str_bobot}
                    Bertindaklah sebagai pakar Linguistik Forensik Siber. Jelaskan dalam 2 atau 3 kalimat santun bahasa Indonesia,
                    keterkaitan makna kata kunci di atas sehingga memutuskan sebagai {label_prediksi} dan sanggah jika terdapat kesalahan.
                    """

                    db_cache_lokal = muat_cache_disk_lokal()
                    kunci_pencarian = buat_kunci_cache_lokal(teks_target, pilihan_model, prompt_skenario)

                    if kunci_pencarian in db_cache_lokal:
                        gemini_text = db_cache_lokal[kunci_pencarian]
                        cache_badge = '<span class="cs-pill cs-pill-emerald">Cache Hit</span>'
                    else:
                        try:
                            with st.spinner("Menghubungi OpenRouter Cloud..."):
                                gemini_text = ambil_narasi_openrouter_live(prompt_skenario)
                            db_cache_lokal[kunci_pencarian] = gemini_text
                            simpan_cache_disk_lokal(db_cache_lokal)
                            cache_badge = '<span class="cs-pill cs-pill-cyan">OpenRouter Live</span>'
                        except Exception:
                            gemini_text = buat_analisis_forensik_lokal(label_prediksi, bobot_features)
                            cache_badge = '<span class="cs-pill cs-pill-amber">Local Fallback</span>'

                    safe_gemini = html.escape(gemini_text)
                    model_short = 'SVM' if 'SVM' in pilihan_model else 'Naïve Bayes'
                    st.markdown(f"""
                    <div class="cs-ai-card">
                      <div class="cs-ai-header">
                        <span class="cs-ai-title">{ICON_SPARKLES} Telaah Linguistik Forensik AI · {model_short}</span>
                        {cache_badge}
                      </div>
                      <p class="cs-ai-body">
                        {safe_gemini}
                      </p>
                    </div>
                    """, unsafe_allow_html=True)

    # ── TAB 3: BENCHMARK & METRIK MODEL ───────────────────────────────────────
    with tab_benchmark:
        if 'benchmark_data' in st.session_state and st.session_state.benchmark_data is not None:
            bm = st.session_state.benchmark_data
            b1, b2, b3, b4 = st.columns(4)
            with b1:
                st.markdown(f"""
                <div class="cs-kpi">
                  <div class="cs-kpi-label">Preprocessing + TF-IDF</div>
                  <div class="cs-kpi-val" style="font-size:20px; margin-top:6px;">{bm['t_prep']:.1f} ms</div>
                  <div class="cs-kpi-sub">{bm['t_prep']/bm['n_tweets']:.2f} ms / item</div>
                </div>
                """, unsafe_allow_html=True)
            with b2:
                st.markdown(f"""
                <div class="cs-kpi">
                  <div class="cs-kpi-label">Latensi SVM</div>
                  <div class="cs-kpi-val" style="font-size:20px; margin-top:6px; color:#38bdf8;">{bm['t_svm']:.2f} ms</div>
                  <div class="cs-kpi-sub">{bm['avg_svm']:.3f} ms / item</div>
                </div>
                """, unsafe_allow_html=True)
            with b3:
                st.markdown(f"""
                <div class="cs-kpi">
                  <div class="cs-kpi-label">Latensi Naïve Bayes</div>
                  <div class="cs-kpi-val" style="font-size:20px; margin-top:6px; color:#fbbf24;">{bm['t_nb']:.2f} ms</div>
                  <div class="cs-kpi-sub">{bm['avg_nb']:.3f} ms / item</div>
                </div>
                """, unsafe_allow_html=True)
            with b4:
                label_speed = f"{bm['speedup']:.2f}x" if bm['speedup'] >= 1 else f"{1/bm['speedup']:.2f}x"
                sub_speed = "NB lebih cepat" if bm['speedup'] >= 1 else "SVM lebih cepat"
                st.markdown(f"""
                <div class="cs-kpi">
                  <div class="cs-kpi-label">Rasio Kecepatan</div>
                  <div class="cs-kpi-val" style="font-size:20px; margin-top:6px; color:#10b981;">{label_speed}</div>
                  <div class="cs-kpi-sub">{sub_speed}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

            fig_lat = go.Figure(go.Bar(
                x=['TF-IDF Preprocessing', 'Inferensi SVM', 'Inferensi Naïve Bayes'],
                y=[bm['t_prep'], bm['t_svm'], bm['t_nb']],
                marker_color=['#71717a', '#38bdf8', '#fbbf24'],
                text=[f"{bm['t_prep']:.2f} ms", f"{bm['t_svm']:.2f} ms", f"{bm['t_nb']:.2f} ms"],
                textposition='auto',
                textfont=dict(family='JetBrains Mono', size=11, color='#fafafa')
            ))
            fig_lat.update_layout(
                title=dict(text="Profil Latensi Pipeline Eksekusi (ms)", font=dict(size=13, color="#fafafa", family="Inter")),
                paper_bgcolor='rgba(17,17,21,1)',
                plot_bgcolor='rgba(17,17,21,1)',
                font=dict(color='#a1a1aa', family='Inter', size=11),
                height=240,
                margin=dict(l=16, r=16, t=40, b=24),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.06)', zeroline=False)
            )
            st.plotly_chart(fig_lat, width="stretch", config={'displayModeBar': False})

        st.markdown("<div style='font-size: 14px; font-weight: 600; color: #fafafa; margin: 16px 0 10px 0;'>Evaluasi Model Pelatihan (13.165 Baris Dataset)</div>", unsafe_allow_html=True)

        col_svm, col_nb = st.columns(2)
        with col_svm:
            st.markdown(f"""
            <div class="cs-card">
              <div class="cs-card-header">
                <span class="cs-card-title"><span class="cs-dot dot-cyan"></span>Support Vector Machine (SVM)</span>
                <span class="cs-pill cs-pill-cyan">Akurasi Unggul</span>
              </div>
              <div class="cs-subgrid">
                <div class="cs-subbox"><div class="cs-sublabel">Accuracy</div><div class="cs-subval" style="color: #38bdf8;">86.75%</div></div>
                <div class="cs-subbox"><div class="cs-sublabel">Precision</div><div class="cs-subval">86.47%</div></div>
                <div class="cs-subbox"><div class="cs-sublabel">Recall</div><div class="cs-subval">86.59%</div></div>
                <div class="cs-subbox"><div class="cs-sublabel">F1-Score</div><div class="cs-subval">86.53%</div></div>
              </div>
              <p style="font-size: 12px; color: #71717a; margin: 12px 0 0 0;">Optimal pada kestabilan margin linier untuk membedakan konteks teks implisit.</p>
            </div>
            """, unsafe_allow_html=True)

        with col_nb:
            st.markdown(f"""
            <div class="cs-card">
              <div class="cs-card-header">
                <span class="cs-card-title"><span class="cs-dot dot-amber"></span>Multinomial Naïve Bayes (NB)</span>
                <span class="cs-pill cs-pill-amber">Kecepatan Unggul</span>
              </div>
              <div class="cs-subgrid">
                <div class="cs-subbox"><div class="cs-sublabel">Accuracy</div><div class="cs-subval" style="color: #fbbf24;">84.62%</div></div>
                <div class="cs-subbox"><div class="cs-sublabel">Precision</div><div class="cs-subval">86.27%</div></div>
                <div class="cs-subbox"><div class="cs-sublabel">Recall</div><div class="cs-subval">83.04%</div></div>
                <div class="cs-subbox"><div class="cs-sublabel">F1-Score</div><div class="cs-subval">83.76%</div></div>
              </div>
              <p style="font-size: 12px; color: #71717a; margin: 12px 0 0 0;">Komputasi sangat ringan berbasis perkalian probabilitas frekuensi kata.</p>
            </div>
            """, unsafe_allow_html=True)

else:
    # ── 🏁 MODERN EMPTY STATE (COMMAND CENTER OVERVIEW) ───────────────────────
    st.markdown(f"""
    <div class="cs-card">
      <div class="cs-card-header">
        <span class="cs-card-title">{ICON_ACTIVITY} Alur Kerja Analisis Real-Time</span>
        <span class="cs-pill">Siap Menerima Input</span>
      </div>
      <div class="cs-step-grid">
        <div class="cs-step-item">
          <div class="cs-step-num">01 / AKUISISI</div>
          <div class="cs-step-title">Pilih Platform & Target</div>
          <div class="cs-step-desc">Tentukan sumber data (Twitter / X, TikTok, atau Instagram) dan masukkan kata kunci atau URL postingan di sidebar kiri.</div>
        </div>
        <div class="cs-step-item">
          <div class="cs-step-num">02 / KLASIFIKASI</div>
          <div class="cs-step-title">Inferensi Ganda ML</div>
          <div class="cs-step-desc">Teks dibersihkan otomatis dan diprediksi serentak menggunakan SVM Linear dan Multinomial Naïve Bayes.</div>
        </div>
        <div class="cs-step-item">
          <div class="cs-step-num">03 / FORENSIK</div>
          <div class="cs-step-title">Bedah LIME & AI</div>
          <div class="cs-step-desc">Klik baris mana saja pada tabel untuk melihat bobot kata kunci LIME dan telaah linguistik forensik AI.</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown(f"""
        <div class="cs-card">
          <div class="cs-card-header">
            <span class="cs-card-title">{ICON_CPU} Spesifikasi Model Klasifikasi</span>
            <span class="cs-pill cs-pill-emerald"><span class="cs-dot dot-emerald"></span>Terlatih</span>
          </div>
          <div style="font-size: 13px; color: #a1a1aa; line-height: 1.8;">
            <div style="display:flex; justify-content:space-between; border-bottom: 1px solid rgba(255,255,255,0.05); padding: 4px 0;">
              <span>Support Vector Machine (Linear)</span>
              <span style="font-family: var(--font-mono); color: #38bdf8;">86.75% Acc</span>
            </div>
            <div style="display:flex; justify-content:space-between; border-bottom: 1px solid rgba(255,255,255,0.05); padding: 4px 0;">
              <span>Multinomial Naïve Bayes</span>
              <span style="font-family: var(--font-mono); color: #fbbf24;">84.62% Acc</span>
            </div>
            <div style="display:flex; justify-content:space-between; padding: 4px 0;">
              <span>TF-IDF Vectorizer</span>
              <span style="font-family: var(--font-mono); color: #e4e4e7;">11.897 Fitur</span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with c_right:
        st.markdown(f"""
        <div class="cs-card">
          <div class="cs-card-header">
            <span class="cs-card-title">{ICON_SPARKLES} Lapisan Explainability (XAI)</span>
            <span class="cs-pill cs-pill-cyan">Hybrid</span>
          </div>
          <div style="font-size: 13px; color: #a1a1aa; line-height: 1.8;">
            <div style="display:flex; justify-content:space-between; border-bottom: 1px solid rgba(255,255,255,0.05); padding: 4px 0;">
              <span>Feature Attribution</span>
              <span style="font-family: var(--font-mono); color: #e4e4e7;">LIME Text Explainer</span>
            </div>
            <div style="display:flex; justify-content:space-between; border-bottom: 1px solid rgba(255,255,255,0.05); padding: 4px 0;">
              <span>Contextual Narrative</span>
              <span style="font-family: var(--font-mono); color: #e4e4e7;">OpenRouter LLM</span>
            </div>
            <div style="display:flex; justify-content:space-between; padding: 4px 0;">
              <span>Disk Cache</span>
              <span style="font-family: var(--font-mono); color: #10b981;">Aktif (ai_cache.json)</span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)
