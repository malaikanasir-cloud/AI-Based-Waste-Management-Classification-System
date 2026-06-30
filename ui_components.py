# ui_components.py
import streamlit as st
from utils import LOGO_SVG, CATEGORY_ICONS, CATEGORIES



def inject_custom_css() -> None:
    """Inject all custom CSS styles into the Streamlit app"""
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --brand: #673de6;
  --brand-dark: #5025d1;
  --brand-light: #f3f0fe;
  --brand-mid: #ede8fd;
  --surface: #ffffff;
  --bg: #f8f7fc;
  --border: #e8e5f0;
  --text: #1a1523;
  --muted: #6e6a7c;
  --subtle: #9e99ab;
  --success: #059669;
  --warn: #d97706;
  --danger: #dc2626;
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-xl: 20px;
  --font: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* ─── Reset Streamlit chrome ─── */
html, body, [data-testid="stAppViewContainer"], [class*="css"] {
  font-family: var(--font) !important;
  background: var(--bg) !important;
  color: var(--text) !important;
  -webkit-font-smoothing: antialiased;
}

/* Hide Streamlit default header */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
header {
  display: none !important;
  height: 0px !important;
}

/* ─── KILL the thin "running"/loading bar completely ───
   This is the manhoos patli white line that shows under the navbar
   while the app is loading / rerunning on every button click. */
[data-testid="stDecoration"],
div[data-testid="stDecoration"],
#root [data-testid="stDecoration"],
.stApp [data-testid="stDecoration"],
[data-testid="stDecoration"] > div,
[data-testid="stDecoration"] * {
  display: none !important;
  visibility: hidden !important;
  height: 0 !important;
  max-height: 0 !important;
  min-height: 0 !important;
  width: 0 !important;
  opacity: 0 !important;
  background: transparent !important;
  background-image: none !important;
  background-color: transparent !important;
  position: absolute !important;
  top: -9999px !important;
  left: -9999px !important;
  pointer-events: none !important;
  z-index: -1 !important;
  border: none !important;
  box-shadow: none !important;
}

/* ─── Stop Streamlit from dimming/fading the whole app during reruns ───
   This is what causes the navbar to look greyed-out on every button click. */
.stApp[data-stale="true"],
[data-stale="true"],
.stApp,
[data-testid="stAppViewContainer"] {
  opacity: 1 !important;
  transition: none !important;
}

.wiq-nav {
  opacity: 1 !important;
}

/* Base structural canvas */
.block-container {
  padding-top: 80px !important;
  padding-left: 24px !important;
  padding-right: 24px !important;
  padding-bottom: 24px !important;
  max-width: 100% !important;
  background: var(--bg) !important;
}

/* ── Pull entire app to the very top — no white gap above navbar ── */
[data-testid="stAppViewBlockContainer"],
.stAppViewBlockContainer,
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
.main .block-container,
div[data-testid="stVerticalBlock"] {
  padding-top: 0px !important;
  margin-top: 0px !important;
}

/* Nuclear: kill injected top spacing on root wrappers */
#root > div,
#root > div > div,
#root > div > div > div {
  margin-top: 0 !important;
  padding-top: 0 !important;
}

/* Tab strip is now first visible child (navbar is fixed/out of flow) */
div[data-testid="stVerticalBlock"] > div:first-child {
  padding-top: 0px !important;
  margin-top: 0px !important;
  padding-bottom: 0px !important;
  margin-bottom: 0px !important;
}

.wiq-shell,
.main {
  background: var(--bg) !important;
}

.main {
  margin-top: 0 !important;
  padding-top: 0 !important;
}

.stApp {
  margin-top: 0 !important;
  padding-top: 0 !important;
}

[data-testid="stSidebar"],
footer { display: none !important; }

/* Remove column dividers */
[data-testid="stHorizontalBlock"],
[data-testid="stHorizontalBlock"] > div {
  border: none !important;
  box-shadow: none !important;
  outline: none !important;
}

/* Hide hr separators */
hr,
[data-testid="stMarkdownContainer"] hr,
[data-testid="stSeparatorBlock"],
[data-testid="stSeparatorBlock"] hr {
  display: none !important;
  height: 0 !important;
  margin: 0 !important;
  border: none !important;
}

/* ─── Navbar — fixed to very top of viewport ─── */
.wiq-nav {
  background: #ffffff !important;
  border-bottom: 1px solid var(--border) !important;
  border-top: none !important;
  border-left: none !important;
  border-right: none !important;
  padding: 16px 24px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  min-height: 64px !important;
  position: fixed !important;
  top: 0 !important;
  left: 0 !important;
  right: 0 !important;
  margin: 0 !important;
  z-index: 999999 !important;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04) !important;
}
.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
}
.nav-logo-wrap {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #673de6 0%, #5025d1 100%);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.nav-logo-wrap svg { width: 28px; height: 28px; }
.nav-wordmark { font-size: 17px; font-weight: 800; color: var(--text); letter-spacing: -0.4px; }
.nav-wordmark span { color: var(--brand); }
.nav-right { font-size: 12px; color: var(--subtle); font-weight: 500; letter-spacing: 0.2px; }

/* ─── Tab strip ─── */
.wiq-tabs-container {
  background: #ffffff;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md);
  padding: 6px !important;
  margin-top: 16px !important;
  margin-bottom: 24px !important;
  box-shadow: 0 2px 8px rgba(0,0,0,0.02);
  width: 100%;
  display: flex !important;
}

/* Make sure tab buttons fill the strip properly */
.wiq-tabs-container > div,
.wiq-tabs-inner {
  width: 100% !important;
  display: flex !important;
}

/* Tab inner buttons */
.wiq-tabs-inner [data-testid="column"],
.wiq-tabs-inner div[data-testid="stBlock"],
.wiq-tabs-inner div[data-testid="element-container"] {
  padding: 0 !important;
  margin: 0 !important;
  gap: 0 !important;
  border: none !important;
}

.wiq-tabs-inner .stButton > button {
  width: 100% !important;
  height: 42px !important;
  background: transparent !important;
  border: none !important;
  border-radius: var(--radius-sm) !important;
  color: var(--muted) !important;
  font-size: 14px !important;
  font-weight: 600 !important;
  padding: 0 12px !important;
  box-shadow: none !important;
  transition: all 0.2s ease !important;
  letter-spacing: -0.1px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  line-height: 1 !important;
}

.wiq-tabs-inner .stButton > button:hover {
  color: var(--brand) !important;
  background: var(--brand-light) !important;
}

/* Active tab button */
button[data-testid="stBaseButton-primary"] {
  color: #ffffff !important;
  background: var(--brand) !important;
  border: 1px solid var(--brand) !important;
  box-shadow: 0 4px 12px rgba(103,61,230,0.18) !important;
}
button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-primary"]:focus,
button[data-testid="stBaseButton-primary"]:active {
  background: var(--brand-dark) !important;
  border-color: var(--brand-dark) !important;
  color: #ffffff !important;
  box-shadow: none !important;
}

/* Secondary Button Reset */
button[data-testid="stBaseButton-secondary"] {
  background: transparent !important;
  border: none !important;
  color: var(--muted) !important;
}
button[data-testid="stBaseButton-secondary"]:hover {
  color: var(--brand) !important;
  background: var(--brand-light) !important;
}

/* ─── Shell / page content ─── */
.wiq-shell {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0;
}

/* ─── Hero ─── */
.wiq-hero {
  background: linear-gradient(118deg, #673de6 0%, #5025d1 100%);
  border-radius: var(--radius-xl);
  padding: clamp(28px, 4vw, 48px);
  margin-bottom: 28px;
  color: #fff;
  position: relative;
  overflow: hidden;
}
.wiq-hero::before {
  content: '';
  position: absolute;
  width: 320px; height: 320px;
  border-radius: 50%;
  background: rgba(255,255,255,0.06);
  top: -100px; right: -80px;
}
.wiq-hero::after {
  content: '';
  position: absolute;
  width: 200px; height: 200px;
  border-radius: 50%;
  background: rgba(255,255,255,0.04);
  bottom: -80px; left: 30%;
}
.hero-inner { position: relative; z-index: 1; display: grid; grid-template-columns: 1.3fr 1fr; gap: 40px; align-items: center; }
.hero-badge {
  display: inline-flex; align-items: center; gap: 6px;
  background: rgba(255,255,255,0.15);
  border: 1px solid rgba(255,255,255,0.2);
  color: rgba(255,255,255,0.95);
  font-size: 11px; font-weight: 700;
  letter-spacing: 1.2px; text-transform: uppercase;
  padding: 5px 12px; border-radius: 100px;
  margin-bottom: 16px;
}
.hero-title { font-size: clamp(26px, 3.5vw, 42px); font-weight: 800; line-height: 1.1; letter-spacing: -1px; margin: 0 0 12px; color: #fff; }
.hero-desc { font-size: 15px; color: rgba(255,255,255,0.75); line-height: 1.7; margin: 0 0 22px; max-width: 500px; }
.hero-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.hero-chip {
  background: rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.18);
  color: rgba(255,255,255,0.9);
  font-size: 12px; font-weight: 600;
  padding: 5px 12px; border-radius: 100px;
}
.hero-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.hstat {
  background: rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.18);
  border-radius: var(--radius-lg);
  padding: 18px;
  backdrop-filter: blur(8px);
}
.hstat.wide { grid-column: 1/-1; }
.hstat-num { font-size: 32px; font-weight: 800; color: #fff; letter-spacing: -1px; line-height: 1; }
.hstat-num sup { font-size: 14px; font-weight: 600; opacity: 0.7; }
.hstat-lbl { font-size: 11px; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase; color: rgba(255,255,255,0.6); margin-top: 4px; }

/* ─── Page header ─── */
.page-hdr {
  display: flex; align-items: center; gap: 14px;
  margin-bottom: 24px;
}
.page-hdr-icon {
  width: 40px; height: 40px;
  background: var(--brand-light);
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  color: var(--brand);
  flex-shrink: 0;
}
.page-hdr-icon svg { width: 20px; height: 20px; }
.page-hdr-label { font-size: 11px; font-weight: 700; letter-spacing: 1.4px; text-transform: uppercase; color: var(--subtle); margin-bottom: 2px; }
.page-hdr-title { font-size: 22px; font-weight: 800; color: var(--text); letter-spacing: -0.5px; }

/* ─── Card ─── */
.wiq-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: clamp(18px, 2vw, 24px);
  margin-bottom: 16px;
}
.card-section-label {
  font-size: 11px; font-weight: 700; letter-spacing: 1.4px;
  text-transform: uppercase; color: var(--brand);
  margin-bottom: 3px;
}
.card-title { font-size: 16px; font-weight: 700; color: var(--text); margin-bottom: 18px; }

/* ─── File uploader ─── */
[data-testid="stFileUploaderDropzone"] {
  background: var(--brand-light) !important;
  border: 1.5px dashed #c4b5fd !important;
  border-radius: var(--radius-md) !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
  border-color: var(--brand) !important;
  background: var(--brand-mid) !important;
}

/* ─── Result ─── */
.result-header {
  display: flex; align-items: center; gap: 14px;
  padding: 18px;
  background: var(--brand-light);
  border: 1px solid #d8d0f9;
  border-radius: var(--radius-md);
  margin-bottom: 14px;
}
.result-cat-icon {
  width: 52px; height: 52px;
  background: #fff;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.result-cat-icon svg { width: 24px; height: 24px; }
.result-eyebrow { font-size: 10px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; color: var(--muted); margin-bottom: 3px; }
.result-name { font-size: 28px; font-weight: 800; color: var(--text); letter-spacing: -0.8px; text-transform: capitalize; }

.conf-wrap {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-md); padding: 16px 18px; margin-bottom: 12px;
}
.conf-top { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }
.conf-label { font-size: 12px; font-weight: 600; color: var(--muted); }
.conf-score { font-size: 26px; font-weight: 800; color: var(--brand); letter-spacing: -0.6px; }
.conf-track { height: 6px; background: var(--brand-light); border-radius: 100px; overflow: hidden; }
.conf-fill { height: 100%; background: var(--brand); border-radius: 100px; transition: width 1s ease; }

.info-block {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-md); padding: 14px 16px; margin-bottom: 10px;
}
.info-block.green { background: #ecfdf5; border-color: #a7f3d0; }
.info-block-head {
  font-size: 11px; font-weight: 700; letter-spacing: 1.3px;
  text-transform: uppercase; color: var(--text); margin-bottom: 6px;
  display: flex; align-items: center; gap: 6px;
}
.info-block-head svg { width: 13px; height: 13px; color: var(--brand); }
.info-block-body { font-size: 13.5px; line-height: 1.65; color: var(--muted); }

.warn-strip {
  display: flex; align-items: flex-start; gap: 10px;
  background: #fffbeb; border: 1px solid #fde68a;
  border-radius: var(--radius-md); padding: 12px 14px;
  margin-bottom: 12px; font-size: 13px; font-weight: 500;
  color: #92400e; line-height: 1.55;
}

.empty-state {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; padding: 52px 20px; text-align: center; color: var(--muted);
}
.empty-icon {
  width: 56px; height: 56px; border-radius: 50%;
  background: var(--brand-light); color: var(--brand);
  display: flex; align-items: center; justify-content: center; margin-bottom: 14px;
}
.empty-icon svg { width: 26px; height: 26px; }
.empty-title { font-size: 15px; font-weight: 700; color: var(--text); margin: 0 0 6px; }
.empty-desc { font-size: 13px; line-height: 1.6; max-width: 260px; margin: 0; }

/* ─── Metric grid ─── */
.metrics-grid {
  display: grid; grid-template-columns: repeat(4, 1fr);
  gap: 14px; margin-bottom: 24px;
}
.metric-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-lg); padding: 20px;
  border-top: 3px solid var(--brand);
  transition: transform 0.2s;
}
.metric-card:hover { transform: translateY(-2px); }
.metric-val { font-size: 32px; font-weight: 800; color: var(--text); letter-spacing: -1px; line-height: 1; margin-bottom: 4px; }
.metric-name { font-size: 11px; font-weight: 700; letter-spacing: 1.3px; text-transform: uppercase; color: var(--subtle); margin-bottom: 5px; }
.metric-desc { font-size: 12px; color: var(--muted); line-height: 1.5; }

/* ─── History ─── */
.hist-row {
  display: grid; grid-template-columns: 44px 1fr auto;
  gap: 14px; align-items: center;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-md); padding: 14px 16px;
  margin-bottom: 10px; transition: border-color 0.15s;
}
.hist-row:hover { border-color: #c4b5fd; }
.hist-icon {
  width: 44px; height: 44px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.hist-icon svg { width: 20px; height: 20px; }
.hist-cat { font-size: 14px; font-weight: 700; color: var(--text); text-transform: capitalize; margin-bottom: 2px; }
.hist-meta { font-size: 12px; color: var(--subtle); }
.hist-conf { font-size: 18px; font-weight: 800; color: var(--brand); letter-spacing: -0.3px; text-align: right; }
.hist-conf small { display: block; font-size: 10px; font-weight: 600; color: var(--subtle); letter-spacing: 1px; text-transform: uppercase; }

/* ─── Admin ─── */
.admin-login-wrap {
  max-width: 400px; margin: 32px auto;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-xl); padding: 32px; box-shadow: 0 8px 32px rgba(103,61,230,0.08);
}
.login-icon {
  width: 48px; height: 48px; border-radius: 12px;
  background: var(--brand-light); color: var(--brand);
  display: flex; align-items: center; justify-content: center; margin-bottom: 16px;
}
.login-icon svg { width: 22px; height: 22px; }
.login-title { font-size: 20px; font-weight: 800; color: var(--text); margin: 0 0 4px; letter-spacing: -0.4px; }
.login-sub { font-size: 13px; color: var(--muted); margin: 0 0 20px; line-height: 1.55; }

.log-entry {
  display: flex; align-items: center; gap: 10px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-sm); padding: 9px 13px;
  margin-bottom: 6px; font-size: 13px; color: var(--text);
}
.log-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.log-time { font-size: 11px; color: var(--subtle); font-weight: 600; min-width: 46px; }
.log-msg { flex: 1; }

/* ─── Streamlit overrides ─── */
.stButton > button {
  font-family: var(--font) !important;
  font-weight: 600 !important;
  border-radius: var(--radius-md) !important;
  transition: all 0.15s ease !important;
  border: 1px solid var(--border) !important;
  font-size: 14px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  line-height: 1 !important;
}
.stDownloadButton > button {
  background: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  font-weight: 600 !important;
  font-family: var(--font) !important;
}
.stDownloadButton > button:hover { border-color: var(--brand) !important; color: var(--brand) !important; }
.stTextInput > div > div > input {
  border-radius: var(--radius-sm) !important;
  border: 1px solid var(--border) !important;
  font-family: var(--font) !important;
  font-size: 14px !important;
}
.stTextInput > div > div > input:focus {
  border-color: var(--brand) !important;
  box-shadow: 0 0 0 3px rgba(103,61,230,0.1) !important;
}
.stTabs [data-baseweb="tab-list"] {
  gap: 4px; background: var(--brand-light);
  padding: 4px; border-radius: 10px;
}
.stTabs [data-baseweb="tab"] {
  background: transparent; border-radius: 8px !important;
  color: var(--muted); font-weight: 600; font-size: 13px;
  padding: 8px 14px; font-family: var(--font) !important;
}
.stTabs [aria-selected="true"] {
  background: var(--surface) !important; color: var(--brand) !important;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}

/* ─── Footer ─── */
.wiq-footer {
  background: var(--surface); border-top: 1px solid var(--border);
  text-align: center; padding: 18px;
  font-size: 12px; color: var(--subtle); margin-top: 24px;
}

/* ─── Responsive ─── */
@media (max-width: 800px) {
  .hero-inner { grid-template-columns: 1fr; }
  .metrics-grid { grid-template-columns: repeat(2,1fr); }
}
@media (max-width: 560px) {
  .metrics-grid { grid-template-columns: 1fr 1fr; gap: 10px; }
  .hist-row { grid-template-columns: 40px 1fr; }
  .hist-conf { grid-column: 2; }
}
</style>
""", unsafe_allow_html=True)


def render_navbar() -> None:
    """Render the top navigation bar with logo"""
    st.markdown(f"""
<div class="wiq-nav">
  <div class="nav-brand">
    <div class="nav-logo-wrap">{LOGO_SVG}</div>
    <div class="nav-wordmark">Waste<span>IQ</span></div>
  </div>
  <div class="nav-right">v1.0 &nbsp;·&nbsp; MobileNetV2</div>
</div>
""", unsafe_allow_html=True)


def render_tab_strip(current_page: str) -> None:
    """Render the tab navigation strip"""
    pages = [("classify", "Classify"), ("history", "History"), ("evaluation", "Evaluation"), ("admin", "Admin")]

    st.markdown('<div class="wiq-tabs-container"><div class="wiq-tabs-inner">', unsafe_allow_html=True)
    cols = st.columns(len(pages))
    clicked = None
    for col, (key, label) in zip(cols, pages):
        with col:
            if st.button(label, key=f"nav_{key}", use_container_width=True,
                         type="primary" if current_page == key else "secondary"):
                clicked = key
    st.markdown('</div></div>', unsafe_allow_html=True)

    return clicked if clicked else current_page


def page_header(icon_svg: str, eyebrow: str, title: str) -> None:
    """Render a page header with icon, eyebrow text, and title"""
    st.markdown(f"""
<div class="page-hdr">
  <div class="page-hdr-icon">{icon_svg}</div>
  <div>
    <div class="page-hdr-label">{eyebrow}</div>
    <div class="page-hdr-title">{title}</div>
  </div>
</div>
""", unsafe_allow_html=True)


def render_footer() -> None:
    """Render the page footer"""
    st.markdown("""
<div class="wiq-footer">
  <b>WasteIQ</b> — AI-Based Smart Waste Classification Platform &nbsp;·&nbsp; MobileNetV2 &amp; Streamlit &nbsp;·&nbsp; 87% Accuracy
  <br><span style="font-size: 10px;">💾 History is permanently saved to wasteiq_history.json</span>
</div>
""", unsafe_allow_html=True)


def render_classification_result(result: dict) -> None:
    """Render the classification result UI"""
    cat = result["category"]
    conf = result["confidence"]
    info = CATEGORIES[cat]
    icon_svg = CATEGORY_ICONS[cat]

    st.markdown(f"""
<div class="result-header">
  <div class="result-cat-icon" style="color:{info['color']}">{icon_svg}</div>
  <div>
    <div class="result-eyebrow">Detected Category</div>
    <div class="result-name">{cat}</div>
  </div>
</div>
""", unsafe_allow_html=True)

    if result.get("low_conf", False):
        st.markdown(f"""
<div class="warn-strip">
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#b45309" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0;margin-top:1px"><path d="M10.3 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><path d="M12 9v4M12 17h.01"/></svg>
  <div>Low confidence ({conf}%). Classified as <b>Other</b> as a smart fallback — please verify manually.</div>
</div>
""", unsafe_allow_html=True)

    fill = max(0, min(int(conf), 100))
    st.markdown(f"""
<div class="conf-wrap">
  <div class="conf-top">
    <span class="conf-label">AI Confidence Score</span>
    <span class="conf-score">{conf}%</span>
  </div>
  <div class="conf-track"><div class="conf-fill" style="width:{fill}%"></div></div>
</div>
<div class="info-block green">
  <div class="info-block-head">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 4 13V5h8a7 7 0 0 1 7 7 7 7 0 0 1-7 7z"/><path d="M4 5c8 0 13 6 15 15"/></svg>
    Disposal Recommendation
  </div>
  <div class="info-block-body">{info['disposal']}</div>
</div>
<div class="info-block">
  <div class="info-block-head">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>
    How to Dispose
  </div>
  <div class="info-block-body">{info['howTo']}</div>
</div>
""", unsafe_allow_html=True)


def render_empty_state(message: str = "Awaiting analysis",
                       submessage: str = "Upload an image or capture a photo, then click Classify.") -> None:
    """Render an empty state placeholder"""
    sparkle_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/></svg>'
    st.markdown(f"""
<div class="empty-state">
  <div class="empty-icon">{sparkle_svg}</div>
  <p class="empty-title">{message}</p>
  <p class="empty-desc">{submessage}</p>
</div>
""", unsafe_allow_html=True)


def render_hero_section() -> None:
    """Render the hero section on classify page"""
    st.markdown(f"""
<div class="wiq-hero">
  <div class="hero-inner">
    <div>
      <div class="hero-badge">AI Classification Platform</div>
      <h1 class="hero-title">Smart Waste Classification<br>Powered by AI</h1>
      <p class="hero-desc">Upload a photo of any waste item and get instant classification with disposal guidance — helping you recycle right, every time.</p>
      <div class="hero-chips">
        <span class="hero-chip">✨ Real-time Inference</span>
        <span class="hero-chip">🤖 MobileNetV2</span>
        <span class="hero-chip">🗑️ Glass · Metal · Organic · Paper · Plastic</span>
        <span class="hero-chip">📸 Upload or Webcam</span>
      </div>
    </div>
    <div class="hero-stats">
      <div class="hstat">
        <div class="hstat-num">87<sup>%</sup></div>
        <div class="hstat-lbl">Accuracy</div>
      </div>
      <div class="hstat">
        <div class="hstat-num">557</div>
        <div class="hstat-lbl">Test images</div>
      </div>
      <div class="hstat wide">
        <div class="hstat-num">≤ 5s</div>
        <div class="hstat-lbl">Inference time · Smart fallback for low-confidence items</div>
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)