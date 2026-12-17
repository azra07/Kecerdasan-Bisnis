import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import create_engine
from dotenv import load_dotenv

# =============================================================================
# KONFIGURASI HALAMAN
# =============================================================================
st.set_page_config(
    page_title="Property Analytics Dashboard",
    page_icon="⌂",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# CUSTOM CSS: BRIGHT ARCHITECTURAL PROPERTY & HOSPITALITY THEME
# Palet: Warm Linen (#F7F4EE), Sage Pine (#2A5C4D), Terracotta (#C2593A), Ochre (#C8963E)
# =============================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

.stApp {
    background-color: #F7F4EE;
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    color: #23302B;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2.5rem;
}

/* Sidebar hangat & terang */
section[data-testid="stSidebar"] {
    background-color: #EFEAE0;
    border-right: 1px solid #DFD7C6;
}

/* Tag multiselect hijau arsitektur */
span[data-baseweb="tag"],
div[data-testid="stMultiSelect"] span[data-baseweb="tag"] {
    background-color: #2A5C4D !important;
    color: #FFFFFF !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}
span[data-baseweb="tag"] svg {
    fill: #E6F0EC !important;
}

/* Tombol utama Terracotta */
.stButton > button[kind="primary"] {
    background-color: #C2593A !important;
    border: none !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    letter-spacing: 0.2px;
}
.stButton > button[kind="primary"]:hover {
    background-color: #A6482C !important;
}

/* Header Banner Properti */
.property-hero {
    background: linear-gradient(135deg, #FFFFFF 0%, #FAF5EA 62%, #EFE4CE 100%);
    border-radius: 16px;
    padding: 26px 32px;
    margin-bottom: 22px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 24px;
    border: 1px solid #E2D6BE;
    border-left: 6px solid #C2593A;
    box-shadow: 0 6px 20px rgba(42, 92, 77, 0.08);
}
.hero-left {
    flex: 1;
}
.hero-kicker {
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    color: #C2593A !important;
    margin-bottom: 6px;
}
.hero-title {
    font-family: 'DM Serif Display', Georgia, serif;
    font-size: 32px;
    font-weight: 400;
    color: #1D4337 !important;
    line-height: 1.18;
    margin: 0 0 8px 0;
}
.hero-desc {
    font-size: 14px;
    color: #4A5A54 !important;
    margin: 0 0 16px 0;
    max-width: 640px;
}
.hero-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.meta-chip {
    background: #FFFFFF;
    border: 1px solid #D9CCB3;
    color: #264E40;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 12px;
    border-radius: 6px;
}
.hero-svg-wrap {
    flex-shrink: 0;
    display: flex;
    align-items: flex-end;
}

/* Tabs bersih */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background-color: #FFFFFF;
    padding: 6px 8px;
    border-radius: 12px;
    border: 1px solid #E5DEC9;
    margin-bottom: 20px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 10px 18px;
    font-weight: 600;
    font-size: 13.5px;
    color: #55615C;
    background-color: transparent;
}
.stTabs [aria-selected="true"] {
    background-color: #2A5C4D !important;
    color: #FFFFFF !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none;
}

/* Kartu KPI Properti */
.kpi-box {
    background: #FFFFFF;
    border: 1px solid #E5DEC9;
    border-top: 3px solid var(--accent, #2A5C4D);
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 2px 10px rgba(42, 92, 77, 0.05);
    height: 100%;
}
.kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
}
.kpi-label {
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    color: #6B7570;
}
.kpi-val {
    font-size: 25px;
    font-weight: 800;
    color: #1D352D;
    line-height: 1.15;
    margin-bottom: 6px;
}
.kpi-note {
    font-size: 12px;
    font-weight: 600;
    color: var(--note-col, #2A5C4D);
    background: var(--note-bg, #EBF5F0);
    display: inline-block;
    padding: 2px 9px;
    border-radius: 5px;
}

/* Header & Frame Grafik Terpisah (anti-tumpuk judul vs legenda) */
.chart-head {
    background-color: #FFFFFF;
    border: 1px solid #E5DEC9;
    border-bottom: none;
    border-radius: 12px 12px 0 0;
    padding: 16px 20px 6px 20px;
    margin-top: 4px;
}
.chart-title {
    font-size: 15.5px;
    font-weight: 700;
    color: #1D4337;
    margin: 0 0 2px 0;
    line-height: 1.3;
}
.chart-sub {
    font-size: 12px;
    color: #6B7570;
    margin: 0;
}
.stPlotlyChart {
    background-color: #FFFFFF;
    border: 1px solid #E5DEC9;
    border-top: none;
    border-radius: 0 0 12px 12px;
    padding: 4px 14px 10px 14px;
    box-shadow: 0 2px 10px rgba(42, 92, 77, 0.05);
    margin-bottom: 18px;
}

/* Judul seksi editorial */
.sec-heading {
    font-family: 'DM Serif Display', Georgia, serif;
    font-size: 22px;
    color: #1D4337;
    margin: 8px 0 4px 0;
}
.sec-sub {
    font-size: 13px;
    color: #64706B;
    margin-bottom: 14px;
}

/* Kartu Denah Unit Kamar */
.blok-panel {
    background: #FFFFFF;
    border: 1px solid #E5DEC9;
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 16px;
}
.blok-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #EFEAE0;
    padding-bottom: 8px;
    margin-bottom: 12px;
}
.blok-name {
    font-weight: 800;
    font-size: 14.5px;
    color: #1D4337;
}
.blok-count {
    font-size: 12px;
    color: #64706B;
    font-weight: 600;
}
.room-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(128px, 1fr));
    gap: 10px;
}
.room-tile {
    background: #FCFBF8;
    border: 1px solid #E3DCCB;
    border-top: 3px solid var(--roof, #C2593A);
    border-radius: 8px;
    padding: 10px 11px;
}
.room-code-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
}
.room-code {
    font-weight: 800;
    font-size: 13.5px;
    color: #1D352D;
}
.room-ac {
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
    background: var(--ac-bg, #EBF5F0);
    color: var(--ac-col, #2A5C4D);
}
.room-meta {
    font-size: 11px;
    color: #64706B;
    margin-bottom: 6px;
}
.occ-track {
    background: #E8E2D5;
    border-radius: 4px;
    height: 6px;
    width: 100%;
    overflow: hidden;
    margin-bottom: 4px;
}
.occ-fill {
    height: 100%;
    border-radius: 4px;
    background: var(--bar-col, #2A5C4D);
}
.room-pct {
    font-size: 11px;
    font-weight: 700;
    color: #23302B;
}

/* Sidebar Brand Card */
.sb-brand {
    background: linear-gradient(135deg, #2A5C4D 0%, #397562 100%);
    color: #FFFFFF;
    padding: 16px 18px;
    border-radius: 12px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    gap: 12px;
    box-shadow: 0 4px 12px rgba(42, 92, 77, 0.16);
}
.sb-info {
    background: #FFFFFF;
    border: 1px solid #DDD5C4;
    border-radius: 10px;
    padding: 14px 16px;
    font-size: 12.5px;
    color: #36413C;
    line-height: 1.65;
}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# KONEKSI DATABASE POSTGRESQL (DWH & MART)
# =============================================================================
load_dotenv()

DB_USER = os.getenv("POSTGRES_USER", "kost_user")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "ganti_dengan_password")
DB_NAME = os.getenv("POSTGRES_DB", "kost_dwh")
DB_HOST = "localhost"
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

DATABASE_URI = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


@st.cache_resource
def get_engine():
    return create_engine(DATABASE_URI)


@st.cache_data(ttl=300)
def load_data():
    engine = get_engine()
    with engine.connect() as conn:
        df_fin = pd.read_sql("SELECT * FROM mart.mart_finansial_bulanan ORDER BY periode_bulan", conn)
        df_oku = pd.read_sql("SELECT * FROM mart.mart_okupansi_harian ORDER BY tanggal", conn)
        df_util = pd.read_sql("SELECT * FROM mart.mart_utilitas_beban ORDER BY tahun, bulan", conn)
        df_ml_pred = pd.read_sql("SELECT * FROM mart.prediksi_okupansi_ml ORDER BY tanggal", conn)
        df_ml_clus = pd.read_sql("SELECT * FROM mart.segmentasi_daerah_asal_ml ORDER BY total_transaksi DESC", conn)

        df_blok = pd.read_sql("""
            SELECT
                w.tahun,
                b.nama_blok,
                f.tipe_sewa,
                COUNT(f.transaksi_id) AS jumlah_transaksi,
                SUM(f.total_tagihan_rp) AS total_pendapatan
            FROM dwh.fact_transaksi_sewa f
            JOIN dwh.dim_kamar k ON f.kamar_key = k.kamar_key
            JOIN dwh.dim_blok b ON k.blok_id = b.blok_id
            JOIN dwh.dim_waktu w ON f.waktu_masuk_key = w.waktu_key
            GROUP BY w.tahun, b.nama_blok, f.tipe_sewa
            ORDER BY w.tahun, total_pendapatan DESC
        """, conn)

        df_rooms = pd.read_sql("""
            SELECT
                k.kode_kamar,
                b.nama_blok,
                tf.status_ac,
                tf.luas_kamar_m2,
                tf.tarif_bulanan_dasar,
                w.tahun,
                COUNT(f.okupansi_id) AS malam_terisi,
                COALESCE(SUM(f.pendapatan_proporsional_rp), 0) AS total_pendapatan_kamar
            FROM dwh.dim_kamar k
            JOIN dwh.dim_blok b ON k.blok_id = b.blok_id
            JOIN dwh.dim_tipe_fasilitas tf ON k.tipe_fasilitas_id = tf.tipe_fasilitas_id
            LEFT JOIN dwh.fact_okupansi_harian f ON k.kamar_key = f.kamar_key
            LEFT JOIN dwh.dim_waktu w ON f.waktu_key = w.waktu_key
            GROUP BY k.kode_kamar, b.nama_blok, tf.status_ac, tf.luas_kamar_m2, tf.tarif_bulanan_dasar, w.tahun
            ORDER BY b.nama_blok, k.kode_kamar
        """, conn)

    df_fin["periode_bulan"] = pd.to_datetime(df_fin["periode_bulan"])
    df_oku["tanggal"] = pd.to_datetime(df_oku["tanggal"])
    df_oku["okupansi_aktual_pct"] = (df_oku["total_kamar_terisi"] / 26.0) * 100
    df_oku["revpar_aktual_rp"] = df_oku["pendapatan_harian_rp"] / 26.0
    df_ml_pred["tanggal"] = pd.to_datetime(df_ml_pred["tanggal"])
    df_util["periode"] = pd.to_datetime(
        df_util["tahun"].astype(str) + "-" + df_util["bulan"].astype(str).str.zfill(2) + "-01"
    )

    return df_fin, df_oku, df_util, df_ml_pred, df_ml_clus, df_blok, df_rooms


def format_rp(angka):
    if angka >= 1e9:
        return f"Rp {angka / 1e9:.2f} M"
    elif angka >= 1e6:
        return f"Rp {angka / 1e6:.1f} jt"
    return f"Rp {angka:,.0f}"


ICONS = {
    "house": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20h14V9.5"/><path d="M9 20v-6h6v6"/></svg>',
    "bolt": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
    "trend": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
    "bed": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7v11"/><path d="M21 18v-5a2 2 0 0 0-2-2H3"/><path d="M3 14h18"/><circle cx="7.5" cy="9.5" r="1.5"/></svg>',
    "key": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="7.5" cy="15.5" r="4.5"/><path d="M21 2l-9.6 9.6"/><path d="M15.5 7.5l3 3"/></svg>',
    "layers": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "map": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>',
}


def kpi_card(title, value, subtext, accent, icon_key, note_bg, note_col):
    svg = ICONS.get(icon_key, ICONS["house"])
    html = (
        f'<div class="kpi-box" style="--accent:{accent}; --note-bg:{note_bg}; --note-col:{note_col};">'
        f'<div class="kpi-top"><span class="kpi-label">{title}</span>'
        f'<span style="color:{accent};">{svg}</span></div>'
        f'<div class="kpi-val">{value}</div>'
        f'<span class="kpi-note">{subtext}</span>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_chart(fig, title, subtitle="", height=390, show_legend=True):
    """Render judul kartu terpisah di atas grafik agar judul dan legenda tidak pernah bertumpuk."""
    sub_html = f'<div class="chart-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<div class="chart-head"><div class="chart-title">{title}</div>{sub_html}</div>',
        unsafe_allow_html=True,
    )
    fig.update_layout(
        title=None,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FCFBF8",
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color="#23302B", size=12),
        margin=dict(l=46, r=46, t=46 if show_legend else 20, b=42),
        height=height,
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="left",
            x=0.0,
            title_text="",
            bgcolor="rgba(255,255,255,0)",
            font=dict(size=12, color="#23302B"),
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="#D8D0BE", automargin=True)
    fig.update_yaxes(gridcolor="#EDE8DC", zerolinecolor="#D8D0BE", automargin=True)
    st.plotly_chart(fig, width="stretch")


# Muat data
try:
    df_fin, df_oku, df_util, df_ml_pred, df_ml_clus, df_blok, df_rooms = load_data()
except Exception as e:
    st.error(f"Gagal terhubung ke PostgreSQL Data Warehouse (kost_dwh): {e}")
    st.info("Pastikan container Docker kost_postgres sedang berjalan (docker ps).")
    st.stop()

# =============================================================================
# SIDEBAR (FILTER & IDENTITAS PROPERTI)
# =============================================================================
LOGO_SVG = """
<svg width="36" height="36" viewBox="0 0 40 40" fill="none">
  <rect width="40" height="40" rx="9" fill="#C2593A"/>
  <path d="M8 20L20 10L32 20" stroke="#FAF8F4" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M12 18V30H28V18" stroke="#FAF8F4" stroke-width="2.2" stroke-linejoin="round"/>
  <rect x="17" y="22" width="6" height="8" fill="#E6BE73"/>
</svg>
"""

with st.sidebar:
    st.markdown(
        f'<div class="sb-brand">{LOGO_SVG}<div>'
        f'<div style="font-family:\'DM Serif Display\',Georgia,serif; font-size:19px; line-height:1.1;">Properti Hunian</div>'
        f'<div style="font-size:11px; color:#D7ECE4; letter-spacing:0.4px; margin-top:2px;">Business Intelligence</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    daftar_tahun = sorted(df_fin["tahun"].dropna().unique().tolist())
    tahun_terpilih = st.multiselect(
        "Periode Tahun Analisis",
        options=daftar_tahun,
        default=daftar_tahun,
    )
    if not tahun_terpilih:
        tahun_terpilih = daftar_tahun

    daftar_segmen = sorted(df_ml_clus["kategori_segmen"].dropna().unique().tolist())
    segmen_terpilih = st.multiselect(
        "Segmen Daerah Asal (K-Means)",
        options=daftar_segmen,
        default=daftar_segmen,
    )
    if not segmen_terpilih:
        segmen_terpilih = daftar_segmen

    st.write("")
    if st.button("Muat Ulang Data DWH", width="stretch", type="primary"):
        st.cache_data.clear()
        st.rerun()

    st.write("")
    st.markdown(
        '<div class="sb-info">'
        '<div style="font-weight:800; color:#1D4337; margin-bottom:6px; letter-spacing:0.3px;">SPESIFIKASI ARSITEKTUR</div>'
        '<b>Database:</b> PostgreSQL 16 (<code>kost_dwh</code>)<br>'
        '<b>Lapisan:</b> <code>raw</code> → <code>dwh</code> → <code>mart</code><br>'
        '<b>Properti:</b> 26 Unit Kamar (3 Blok)<br>'
        '<b>Model 1:</b> Forecasting (R² 87,38%)<br>'
        '<b>Model 2:</b> K-Means (Silhouette 0,68)'
        '</div>',
        unsafe_allow_html=True,
    )

# Terapkan filter
fin_f = df_fin[df_fin["tahun"].isin(tahun_terpilih)]
oku_f = df_oku[df_oku["tahun"].isin(tahun_terpilih)]
util_f = df_util[df_util["tahun"].isin(tahun_terpilih)]
blok_f = df_blok[df_blok["tahun"].isin(tahun_terpilih)]
clus_f = df_ml_clus[df_ml_clus["kategori_segmen"].isin(segmen_terpilih)]
rooms_f = df_rooms[df_rooms["tahun"].isin(tahun_terpilih)]

# =============================================================================
# HERO BANNER PROPERTI (TANPA MEREK & TANPA EM-DASH)
# =============================================================================
HOUSE_SKYLINE_SVG = """
<svg width="250" height="106" viewBox="0 0 260 110" fill="none" xmlns="http://www.w3.org/2000/svg">
  <line x1="6" y1="102" x2="254" y2="102" stroke="#C2593A" stroke-opacity="0.4" stroke-width="2" stroke-linecap="round"/>
  <rect x="20" y="84" width="4" height="18" fill="#8C6D46"/>
  <circle cx="22" cy="76" r="12" fill="#4E8570"/>
  <rect x="38" y="60" width="54" height="42" fill="#FFFFFF" stroke="#D5C8B2" stroke-width="1.2"/>
  <polygon points="33,61 65,41 97,61" fill="#C2593A"/>
  <rect x="46" y="70" width="10" height="10" rx="1" fill="#2A5C4D"/>
  <rect x="61" y="70" width="10" height="10" rx="1" fill="#E2B66A"/>
  <rect x="76" y="70" width="10" height="10" rx="1" fill="#2A5C4D"/>
  <rect x="60" y="86" width="11" height="16" fill="#7D523E"/>
  <rect x="96" y="34" width="76" height="68" fill="#FFFFFF" stroke="#D5C8B2" stroke-width="1.2"/>
  <polygon points="90,36 134,12 178,36" fill="#D46542"/>
  <line x1="96" y1="68" x2="172" y2="68" stroke="#E0D6C3" stroke-width="1.8"/>
  <rect x="106" y="44" width="12" height="14" rx="1.5" fill="#E2B66A"/>
  <rect x="128" y="44" width="12" height="14" rx="1.5" fill="#2A5C4D"/>
  <rect x="150" y="44" width="12" height="14" rx="1.5" fill="#E2B66A"/>
  <rect x="106" y="76" width="12" height="12" rx="1.5" fill="#2A5C4D"/>
  <rect x="128" y="80" width="13" height="22" fill="#7D523E"/>
  <rect x="150" y="76" width="12" height="12" rx="1.5" fill="#E2B66A"/>
  <rect x="176" y="56" width="56" height="46" fill="#FAF6EE" stroke="#D5C8B2" stroke-width="1.2"/>
  <polygon points="172,57 204,38 236,57" fill="#B24E30"/>
  <rect x="184" y="66" width="12" height="12" rx="1.5" fill="#E2B66A"/>
  <rect x="212" y="66" width="12" height="12" rx="1.5" fill="#2A5C4D"/>
  <rect x="198" y="84" width="12" height="18" fill="#7D523E"/>
  <rect x="242" y="84" width="4" height="18" fill="#8C6D46"/>
  <circle cx="244" cy="76" r="11" fill="#5A947E"/>
</svg>
"""

st.markdown(
    f'<div class="property-hero">'
    f'<div class="hero-left">'
    f'<div class="hero-kicker">SISTEM INTELIJEN BISNIS PROPERTI HUNIAN</div>'
    f'<div class="hero-title">Executive Dashboard Usaha Kost</div>'
    f'<p class="hero-desc">Pemantauan terpadu kinerja finansial, tingkat keterisian 26 unit kamar pada 3 blok bangunan, '
    f'efisiensi beban listrik AC, serta proyeksi berbasis Machine Learning.</p>'
    f'<div class="hero-meta">'
    f'<span class="meta-chip">Periode {min(tahun_terpilih)} - {max(tahun_terpilih)}</span>'
    f'<span class="meta-chip">26 Unit Kamar • Blok Bawah, Lantai 2, Rumah Sebelah</span>'
    f'<span class="meta-chip">Sumber Langsung: PostgreSQL Data Mart</span>'
    f'</div></div>'
    f'<div class="hero-svg-wrap">{HOUSE_SKYLINE_SVG}</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# =============================================================================
# NAVIGASI 3 TAB UTAMA (TANPA BAGIAN INSIGHT)
# =============================================================================
tab1, tab2, tab3 = st.tabs([
    "Ringkasan & Keuangan",
    "Denah Properti & Utilitas",
    "Analitik Prediktif & Klaster",
])

# -----------------------------------------------------------------------------
# TAB 1: RINGKASAN EKSEKUTIF & KEUANGAN
# -----------------------------------------------------------------------------
with tab1:
    total_pendapatan = fin_f["total_pendapatan"].sum()
    total_beban = fin_f["total_beban_operasional"].sum()
    laba_bersih = fin_f["laba_bersih_operasional"].sum()
    avg_okupansi = oku_f["okupansi_aktual_pct"].mean()
    avg_revpar = oku_f["revpar_aktual_rp"].mean()
    profit_margin = (laba_bersih / total_pendapatan * 100) if total_pendapatan > 0 else 0
    rasio_beban = (total_beban / total_pendapatan * 100) if total_pendapatan > 0 else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Pendapatan Sewa", format_rp(total_pendapatan), f"{int(fin_f['total_transaksi'].sum()):,} transaksi",
                 "#2A5C4D", "house", "#EBF5F0", "#1D4337")
    with c2:
        kpi_card("Beban Operasional", format_rp(total_beban), f"{rasio_beban:.1f}% terhadap omzet",
                 "#C2593A", "bolt", "#FCEEE9", "#A6482C")
    with c3:
        kpi_card("Laba Bersih", format_rp(laba_bersih), f"Margin {profit_margin:.1f}%",
                 "#2E7D5B", "trend", "#E7F6EF", "#1F6245")
    with c4:
        kpi_card("Okupansi Rata-rata", f"{avg_okupansi:.1f}%", "Kapasitas 26 unit kamar",
                 "#C8963E", "bed", "#FBF4E4", "#946B22")
    with c5:
        kpi_card("RevPAR Harian", format_rp(avg_revpar), "Pendapatan / kamar / hari",
                 "#4E6B6B", "key", "#EDF3F3", "#364E4E")

    st.write("")

    fig_fin = go.Figure()
    fig_fin.add_trace(go.Bar(
        x=fin_f["periode_bulan"], y=fin_f["total_pendapatan"],
        name="Pendapatan Sewa", marker_color="#2A5C4D", opacity=0.9
    ))
    fig_fin.add_trace(go.Bar(
        x=fin_f["periode_bulan"], y=fin_f["total_beban_operasional"],
        name="Beban Operasional", marker_color="#C2593A", opacity=0.88
    ))
    fig_fin.add_trace(go.Scatter(
        x=fin_f["periode_bulan"], y=fin_f["laba_bersih_operasional"],
        name="Laba Bersih", mode="lines+markers",
        line=dict(color="#C8963E", width=2.8), marker=dict(size=4.5, color="#946B22")
    ))
    fig_fin.update_layout(
        barmode="group",
        xaxis_title="Periode Bulan",
        yaxis_title="Nominal (Rupiah)",
        hovermode="x unified",
    )
    render_chart(
        fig_fin,
        "Tren Pendapatan Sewa, Beban Operasional, dan Laba Bersih Bulanan",
        "Perbandingan arus kas operasional bulanan dari mart_finansial_bulanan",
        height=400,
        show_legend=True,
    )

    col_a, col_b = st.columns(2)
    with col_a:
        df_blok_agg = blok_f.groupby("nama_blok", as_index=False)["total_pendapatan"].sum()
        fig_blok = px.bar(
            df_blok_agg, x="nama_blok", y="total_pendapatan", color="nama_blok",
            labels={"nama_blok": "Blok Bangunan", "total_pendapatan": "Total Pendapatan (Rp)"},
            text_auto=".2s",
            color_discrete_sequence=["#2A5C4D", "#C2593A", "#C8963E"],
        )
        fig_blok.update_traces(textposition="outside", cliponaxis=False)
        render_chart(
            fig_blok,
            "Kontribusi Pendapatan per Blok Bangunan",
            "Akumulasi omzet sewa pada Blok Bawah, Lantai 2, dan Rumah Sebelah",
            height=350,
            show_legend=False,
        )

    with col_b:
        df_tipe_agg = blok_f.groupby("tipe_sewa", as_index=False)["total_pendapatan"].sum()
        fig_tipe = px.pie(
            df_tipe_agg, names="tipe_sewa", values="total_pendapatan", hole=0.54,
            color_discrete_sequence=["#2A5C4D", "#C8963E"],
        )
        fig_tipe.update_traces(textposition="inside", textinfo="percent+label")
        render_chart(
            fig_tipe,
            "Komposisi Pendapatan: Sewa Bulanan vs Harian",
            "Proporsi omzet antara penyewa kontrak bulanan dan tamu harian",
            height=350,
            show_legend=True,
        )

# -----------------------------------------------------------------------------
# TAB 2: DENAH PROPERTI 26 KAMAR, OKUPANSI & UTILITAS AC
# -----------------------------------------------------------------------------
with tab2:
    st.markdown('<div class="sec-heading">Denah Kinerja 26 Unit Kamar per Blok Bangunan</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sec-sub">Tingkat keterisian historis setiap unit kamar fisik pada periode terpilih '
        '(atap terracotta adalah kamar ber-AC, atap hijau adalah kamar non-AC).</div>',
        unsafe_allow_html=True,
    )

    total_hari_periode = max(1, oku_f["tanggal"].nunique())
    room_summary = rooms_f.groupby(
        ["nama_blok", "kode_kamar", "status_ac", "luas_kamar_m2", "tarif_bulanan_dasar"], as_index=False
    ).agg(
        malam_terisi=("malam_terisi", "sum"),
        pendapatan=("total_pendapatan_kamar", "sum"),
    )
    room_summary["occ_pct"] = (room_summary["malam_terisi"] / total_hari_periode * 100).clip(0, 100)

    urutan_blok = ["Bawah", "Lantai 2", "Rumah sebelah"]
    for nama_blok in urutan_blok:
        sub_b = room_summary[room_summary["nama_blok"] == nama_blok].sort_values("kode_kamar")
        if sub_b.empty:
            continue
        tiles_html = ""
        for _, r in sub_b.iterrows():
            is_ac = str(r["status_ac"]).lower() == "ya"
            roof_col = "#C2593A" if is_ac else "#3E7A65"
            ac_bg = "#FCEEE9" if is_ac else "#EBF5F0"
            ac_col = "#A6482C" if is_ac else "#1D4337"
            ac_lbl = "AC" if is_ac else "Non-AC"
            pct = r["occ_pct"]
            bar_col = "#2A5C4D" if pct >= 65 else ("#C8963E" if pct >= 45 else "#C2593A")
            tiles_html += (
                f'<div class="room-tile" style="--roof:{roof_col}; --ac-bg:{ac_bg}; --ac-col:{ac_col}; --bar-col:{bar_col};">'
                f'<div class="room-code-row"><span class="room-code">{r["kode_kamar"]}</span>'
                f'<span class="room-ac">{ac_lbl}</span></div>'
                f'<div class="room-meta">{int(r["luas_kamar_m2"])} m² • {format_rp(r["tarif_bulanan_dasar"])}/bln</div>'
                f'<div class="occ-track"><div class="occ-fill" style="width:{pct:.0f}%;"></div></div>'
                f'<div class="room-pct">Terisi {pct:.1f}%</div>'
                f'</div>'
            )

        panel_html = (
            f'<div class="blok-panel">'
            f'<div class="blok-header">'
            f'<span class="blok-name">Blok {nama_blok}</span>'
            f'<span class="blok-count">{len(sub_b)} Unit Kamar • Rata-rata Okupansi {sub_b["occ_pct"].mean():.1f}%</span>'
            f'</div>'
            f'<div class="room-grid">{tiles_html}</div>'
            f'</div>'
        )
        st.markdown(panel_html, unsafe_allow_html=True)

    oku_bulanan = oku_f.groupby(["tahun", "bulan"], as_index=False).agg(
        okupansi_pct=("okupansi_aktual_pct", "mean"),
    )
    oku_bulanan["periode"] = pd.to_datetime(
        oku_bulanan["tahun"].astype(str) + "-" + oku_bulanan["bulan"].astype(str).str.zfill(2) + "-01"
    )

    fig_oku = go.Figure()
    fig_oku.add_trace(go.Scatter(
        x=oku_bulanan["periode"], y=oku_bulanan["okupansi_pct"],
        mode="lines+markers", name="Okupansi Bulanan (%)",
        fill="tozeroy",
        line=dict(color="#2A5C4D", width=2.8),
        fillcolor="rgba(42, 92, 77, 0.14)",
        marker=dict(size=5, color="#C2593A"),
    ))
    fig_oku.update_layout(
        xaxis_title="Periode",
        yaxis_title="Tingkat Okupansi (%)",
        hovermode="x unified",
    )
    render_chart(
        fig_oku,
        "Tren Rata-rata Tingkat Okupansi Seluruh Properti (%)",
        "Pergerakan persentase keterisian 26 unit kamar dari waktu ke waktu",
        height=350,
        show_legend=True,
    )

    col_u1, col_u2 = st.columns([3, 2])
    with col_u1:
        fig_util = go.Figure()
        fig_util.add_trace(go.Bar(
            x=util_f["periode"], y=util_f["listrik_pln"],
            name="Tagihan Listrik PLN (Rp)", marker_color="#C8963E", opacity=0.88, yaxis="y"
        ))
        fig_util.add_trace(go.Scatter(
            x=util_f["periode"], y=util_f["kamar_ac_terisi"],
            name="Kamar AC Terisi (Unit)", mode="lines+markers",
            line=dict(color="#2A5C4D", width=2.6), yaxis="y2"
        ))
        fig_util.update_layout(
            xaxis_title="Periode Bulan",
            yaxis=dict(title="Tagihan Listrik PLN (Rp)"),
            yaxis2=dict(title="Kamar AC Terisi (Unit)", overlaying="y", side="right", showgrid=False),
            hovermode="x unified",
        )
        render_chart(
            fig_util,
            "Korelasi Tagihan Listrik PLN vs Jumlah Kamar AC Aktif",
            "Hubungan biaya listrik bulanan terhadap pemakaian 10 unit kamar ber-AC",
            height=380,
            show_legend=True,
        )

    with col_u2:
        oku_libur = oku_f.copy()
        oku_libur["Kategori Hari"] = oku_libur.apply(
            lambda r: "Libur Nasional" if r["is_libur_nasional"]
            else ("Akhir Pekan" if r["is_weekend"] else "Hari Kerja"),
            axis=1,
        )
        df_hari = oku_libur.groupby("Kategori Hari", as_index=False)["okupansi_aktual_pct"].mean()
        fig_hari = px.bar(
            df_hari, x="Kategori Hari", y="okupansi_aktual_pct", color="Kategori Hari",
            labels={"okupansi_aktual_pct": "Okupansi (%)"},
            text_auto=".1f",
            color_discrete_sequence=["#4E6B6B", "#2A5C4D", "#C2593A"],
        )
        fig_hari.update_traces(textposition="outside", cliponaxis=False)
        render_chart(
            fig_hari,
            "Okupansi: Hari Kerja vs Akhir Pekan vs Libur",
            "Rata-rata keterisian berdasarkan kategori kalender harian",
            height=380,
            show_legend=False,
        )

# -----------------------------------------------------------------------------
# TAB 3: ANALITIK PREDIKTIF & KLASTER (MACHINE LEARNING)
# -----------------------------------------------------------------------------
with tab3:
    st.markdown('<div class="sec-heading">Model 1: Prediksi Okupansi Harian (Time-Series Forecasting)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sec-sub">Perbandingan Baseline Linear Regression vs Random Forest vs XGBoost berbasis fitur kalender, cuaca, hari libur, dan lag okupansi.</div>',
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        kpi_card("Model Terpilih", "Linear Reg.", "Terbaik dari 3 model",
                 "#2A5C4D", "layers", "#EBF5F0", "#1D4337")
    with m2:
        kpi_card("MAE (Error)", "0,47 Kamar", "Deviasi < 1 unit/hari",
                 "#C2593A", "bed", "#FCEEE9", "#A6482C")
    with m3:
        kpi_card("Akurasi (R²)", "87,38%", "RMSE 0,88 kamar",
                 "#2E7D5B", "trend", "#E7F6EF", "#1F6245")
    with m4:
        kpi_card("MAPE", "2,56%", "Kesalahan sangat rendah",
                 "#C8963E", "key", "#FBF4E4", "#946B22")

    st.write("")
    eval_path = os.path.join("docs", "evaluasi_model_ml.csv")
    if os.path.exists(eval_path):
        with st.expander("Lihat Tabel Komparasi 3 Model Forecasting"):
            st.dataframe(pd.read_csv(eval_path), width="stretch", hide_index=True)

    fig_pred = go.Figure()
    fig_pred.add_trace(go.Scatter(
        x=df_ml_pred["tanggal"], y=df_ml_pred["total_kamar_terisi"],
        name="Aktual Okupansi (Unit)", line=dict(color="#2A5C4D", width=2.4)
    ))
    fig_pred.add_trace(go.Scatter(
        x=df_ml_pred["tanggal"], y=df_ml_pred["prediksi_kamar_terisi"],
        name="Prediksi ML (Unit)", line=dict(color="#C2593A", width=2.4, dash="dash")
    ))
    fig_pred.update_layout(
        xaxis_title="Tanggal",
        yaxis_title="Jumlah Kamar Terisi (Unit)",
        hovermode="x unified",
    )
    render_chart(
        fig_pred,
        "Evaluasi Actual vs Predicted Okupansi Kamar Harian (2025 - 2026)",
        "Kesesuaian prediksi Linear Regression terhadap data uji aktual (545 hari)",
        height=390,
        show_legend=True,
    )

    st.write("")
    st.markdown('<div class="sec-heading">Model 2: Segmentasi Daerah Asal Tamu (K-Means Clustering)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sec-sub">Pengelompokan kota asal penyewa berdasarkan durasi menginap, total belanja, preferensi sewa harian, dan pilihan kamar AC.</div>',
        unsafe_allow_html=True,
    )

    k1, k2, k3 = st.columns(3)
    with k1:
        kpi_card("Klaster Optimal", "K = 2", "Terpilih via Silhouette",
                 "#2A5C4D", "layers", "#EBF5F0", "#1D4337")
    with k2:
        kpi_card("Silhouette Score", "0,6836", "Pemisahan klaster kuat",
                 "#2E7D5B", "trend", "#E7F6EF", "#1F6245")
    with k3:
        kpi_card("Cakupan Wilayah", f"{len(clus_f)} Kota", "Asal penyewa >= 3 transaksi",
                 "#C8963E", "map", "#FBF4E4", "#946B22")

    st.write("")
    col_c1, col_c2 = st.columns([3, 2])
    with col_c1:
        fig_clus = px.scatter(
            clus_f,
            x="pct_pilihan_ac",
            y="pct_sewa_harian",
            size="total_transaksi",
            color="kategori_segmen",
            hover_name="kota_asal",
            hover_data=["rata_durasi_hari", "rata_belanja_rp", "total_transaksi"],
            labels={
                "pct_pilihan_ac": "Preferensi Kamar AC (%)",
                "pct_sewa_harian": "Preferensi Sewa Harian (%)",
                "kategori_segmen": "Segmen Klaster",
            },
            color_discrete_sequence=["#2A5C4D", "#C2593A", "#C8963E"],
            size_max=42,
        )
        render_chart(
            fig_clus,
            "Peta Segmen Kota Asal: Pilihan Kamar AC vs Sewa Harian",
            "Ukuran gelembung menunjukkan total transaksi dari tiap kota asal",
            height=420,
            show_legend=True,
        )

    with col_c2:
        top10_kota = clus_f.head(10)
        fig_top = px.bar(
            top10_kota.sort_values("total_transaksi"),
            x="total_transaksi", y="kota_asal", color="kategori_segmen",
            orientation="h",
            labels={"total_transaksi": "Jumlah Transaksi", "kota_asal": "Kota Asal"},
            color_discrete_sequence=["#2A5C4D", "#C2593A"],
            text_auto=True,
        )
        render_chart(
            fig_top,
            "Top 10 Kota Asal Penyewa",
            "Daerah asal dengan volume transaksi sewa tertinggi",
            height=420,
            show_legend=False,
        )

    with st.expander("Lihat Tabel Lengkap Segmentasi Kota Asal (mart.segmentasi_daerah_asal_ml)"):
        st.dataframe(clus_f, width="stretch", hide_index=True)
