"""
app.py — Entry point aplikasi Streamlit Dashboard Keuangan Pribadi.
Jalankan dengan: streamlit run app.py
"""

import streamlit as st
from datetime import date

# ── Inisialisasi DB (harus sebelum import halaman lain) ───────────────────────
from utils.database import init_db
init_db()

from utils.auth import require_login, logout
from utils.database import get_settings, get_cashflow_years

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CashFlow Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Import font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Metric cards */
[data-testid="stMetric"] {
    background: var(--background-color, #F9FAFB);
    border: 1px solid rgba(0,0,0,0.07);
    border-radius: 12px;
    padding: 1rem 1.25rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
[data-testid="stMetricValue"] { font-weight: 700; font-size: 1.4rem !important; }
[data-testid="stMetricLabel"] { font-size: 0.8rem !important; color: #6B7280; font-weight: 500; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0C2D5E 0%, #1A3A6B 100%);
}
[data-testid="stSidebar"] * { color: #E5EAF3 !important; }
[data-testid="stSidebar"] .stRadio label { 
    font-size: 0.92rem; 
    padding: 0.4rem 0; 
    cursor: pointer;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.15); }

/* Section headers */
.section-header {
    font-size: 1.05rem;
    font-weight: 600;
    color: #111827;
    margin: 1.5rem 0 0.75rem;
    padding-bottom: 0.4rem;
    border-bottom: 2px solid #E5E7EB;
}

/* Status badges */
.badge-ok   { background:#D1FAE5; color:#065F46; padding:2px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }
.badge-warn { background:#FEF3C7; color:#92400E; padding:2px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }
.badge-over { background:#FEE2E2; color:#991B1B; padding:2px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }

/* Divider */
.spacer { margin: 1rem 0; }

/* Tab styling */
[data-testid="stTabs"] button { font-weight: 500; }

/* Form */
[data-testid="stForm"] {
    border: 1px solid rgba(0,0,0,0.08);
    border-radius: 12px;
    padding: 1.5rem;
}

/* Dataframe */
[data-testid="stDataFrame"] { border-radius: 8px; overflow: hidden; }

/* Positive/negative delta colors */
.positive { color: #059669 !important; }
.negative { color: #DC2626 !important; }
</style>
""", unsafe_allow_html=True)


# ── Session state defaults ────────────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Dashboard"
if "edit_cf_id" not in st.session_state:
    st.session_state["edit_cf_id"] = None

# ── Auth gate ─────────────────────────────────────────────────────────────────
if not require_login():
    st.stop()

# ── Load settings ─────────────────────────────────────────────────────────────
settings = get_settings()
nama     = settings.get("nama_pengguna", "Pengguna")
tahun_aktif = int(settings.get("tahun_aktif", date.today().year))

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
        <div style='text-align:center;padding:1rem 0 0.5rem'>
            <div style='font-size:2rem'>💰</div>
            <div style='font-size:1.1rem;font-weight:700;color:#fff'>CashFlow Dashboard</div>
            <div style='font-size:0.78rem;color:#93C5FD;margin-top:2px'>Halo, {nama} 👋</div>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    # Filter global
    st.markdown("<p style='font-size:0.78rem;font-weight:600;color:#93C5FD;margin-bottom:4px'>FILTER</p>", unsafe_allow_html=True)
    years = get_cashflow_years()
    if tahun_aktif not in years:
        years = sorted([tahun_aktif] + years, reverse=True)

    selected_year  = st.selectbox("📅 Tahun", years, index=years.index(tahun_aktif) if tahun_aktif in years else 0, key="sel_year")
    selected_month = st.selectbox(
        "📅 Bulan",
        options=list(range(1, 13)),
        index=date.today().month - 1,
        format_func=lambda x: ["","Januari","Februari","Maret","April","Mei","Juni",
                                "Juli","Agustus","September","Oktober","November","Desember"][x],
        key="sel_month",
    )

    st.markdown("---")
    st.markdown("<p style='font-size:0.78rem;font-weight:600;color:#93C5FD;margin-bottom:4px'>NAVIGASI</p>", unsafe_allow_html=True)

    NAV_ITEMS = {
        "📊 Dashboard":        "Dashboard",
        "💸 Input Cashflow":   "Input Cashflow",
        "📋 Budget Tracker":   "Budget Tracker",
        "🏦 Hutang & Investasi":"Hutang & Investasi",
        "⚙️ Settings":         "Settings",
    }
    for label, page in NAV_ITEMS.items():
        if st.button(label, key=f"nav_{page}", use_container_width=True):
            st.session_state["active_page"] = page

    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
        logout()

# ── Route ke halaman ──────────────────────────────────────────────────────────
page = st.session_state.get("active_page", "Dashboard")

if page == "Dashboard":
    from pages.dashboard import render
    render(selected_year, selected_month)

elif page == "Input Cashflow":
    from pages.cashflow import render
    render(selected_year, selected_month)

elif page == "Budget Tracker":
    from pages.budget import render
    render(selected_year, selected_month)

elif page == "Hutang & Investasi":
    from pages.hutang_investasi import render
    render()

elif page == "Settings":
    from pages.settings import render
    render()
