import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
import plotly.express as px
import zipfile
import io
import os
import time
import base64
import datetime

# ==========================================
# 1. KONFIGURASI HALAMAN & LOGO LOKAL UNS
# ==========================================
def get_logo_base64():
    for fname in ["logo_uns.png", "logo_uns.jpg", "logo_uns.jpeg", "uns.png"]:
        if os.path.exists(fname):
            with open(fname, "rb") as f:
                ext = fname.split(".")[-1]
                mime = "jpeg" if ext in ["jpg", "jpeg"] else "png"
                return f"data:image/{mime};base64,{base64.b64encode(f.read()).decode()}"
    return None

LOGO_DATA_URI = get_logo_base64()

st.set_page_config(
    page_title="WISUDA UNS - Sistem Informasi Wisuda",
    page_icon=LOGO_DATA_URI if LOGO_DATA_URI else "🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS Glassmorphism + Fix Potongan Atas & Bingkai Grafik Kaca
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Background Mesh Gradient Lembut agar Efek Glass Terlihat Nyata */
    .stApp {
        background:
            radial-gradient(circle at 12% 18%, rgba(14, 165, 233, 0.15) 0%, transparent 38%),
            radial-gradient(circle at 88% 12%, rgba(250, 204, 21, 0.13) 0%, transparent 35%),
            radial-gradient(circle at 75% 85%, rgba(16, 185, 129, 0.10) 0%, transparent 40%),
            linear-gradient(135deg, #EFF6FF 0%, #F8FAFC 50%, #ECFDF5 100%);
        color: #1E293B;
    }

    /* Header Top Bar Transparan & Konten Tidak Kepotong Atas */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 2.6rem !important;
        padding-bottom: 2.5rem !important;
        animation: fadeSlideUp 0.35s ease-out;
    }

    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Sidebar Glassmorphism Ramping HANYA saat Terbuka */
    section[data-testid="stSidebar"][aria-expanded="true"] {
        width: 252px !important;
        min-width: 252px !important;
        max-width: 252px !important;
        background: rgba(255, 255, 255, 0.72) !important;
        backdrop-filter: blur(18px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(18px) saturate(160%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.85);
        box-shadow: 6px 0 30px rgba(15, 23, 42, 0.05);
    }
    section[data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
        padding-left: 0.85rem;
        padding-right: 0.85rem;
    }

    /* Tombol Menu Sidebar Rata Kiri */
    section[data-testid="stSidebar"] .stButton {
        margin-bottom: -6px !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        text-align: left !important;
        border-radius: 12px;
        padding: 0.62rem 0.92rem;
        font-weight: 500;
        font-size: 0.88rem;
        border: 1px solid transparent !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    }
    section[data-testid="stSidebar"] .stButton > button > div {
        width: 100%;
        display: flex;
        justify-content: flex-start;
    }
    section[data-testid="stSidebar"] .stButton > button p {
        text-align: left !important;
        width: 100%;
        margin: 0 !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background-color: transparent !important;
        color: #475569 !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background: rgba(255, 255, 255, 0.78) !important;
        border: 1px solid rgba(186, 230, 253, 0.8) !important;
        color: #0284C7 !important;
        transform: translateX(3px);
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, rgba(224, 242, 254, 0.92), rgba(186, 230, 253, 0.75)) !important;
        border: 1px solid rgba(125, 211, 252, 0.7) !important;
        color: #0284C7 !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.10);
    }

    /* Tombol Sign Out Glass Merah */
    .signout-box .stButton > button {
        background: rgba(254, 242, 242, 0.82) !important;
        backdrop-filter: blur(10px);
        color: #DC2626 !important;
        border: 1px solid rgba(254, 202, 202, 0.9) !important;
        font-weight: 600 !important;
        justify-content: center !important;
    }
    .signout-box .stButton > button p {
        text-align: center !important;
    }
    .signout-box .stButton > button:hover {
        background: rgba(254, 226, 226, 0.96) !important;
        transform: translateY(-1px);
    }

    /* Hero Banner Biru Cerulean UNS dengan Glass Overlay */
    .uns-hero {
        background: linear-gradient(125deg, rgba(0, 119, 182, 0.94) 0%, rgba(2, 132, 199, 0.92) 55%, rgba(14, 165, 233, 0.90) 100%);
        backdrop-filter: blur(14px);
        padding: 1.65rem 2rem;
        border-radius: 22px;
        border: 1px solid rgba(255, 255, 255, 0.35);
        color: #FFFFFF;
        margin-bottom: 1.4rem;
        box-shadow: 0 14px 32px rgba(2, 132, 199, 0.18);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1.2rem;
    }
    .uns-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.20);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        margin-bottom: 0.65rem;
        color: #FFFFFF;
    }
    .uns-hero h1 {
        margin: 0 0 0.4rem 0;
        font-size: 1.65rem;
        font-weight: 800;
        line-height: 1.25;
        color: #FFFFFF;
    }
    .uns-hero h1 span {
        color: #FACC15;
    }
    .uns-hero p {
        margin: 0;
        font-size: 0.88rem;
        color: #E0F2FE;
        max-width: 580px;
        line-height: 1.5;
    }

    /* Glass Widget di Kanan Hero */
    .hero-widget {
        background: rgba(255, 255, 255, 0.84);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.9);
        color: #0F172A;
        padding: 0.95rem 1.25rem;
        border-radius: 16px;
        min-width: 195px;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.12);
        flex-shrink: 0;
    }
    .hero-widget-label {
        font-size: 0.74rem;
        color: #475569;
        font-weight: 600;
    }
    .hero-widget-val {
        font-size: 1.25rem;
        font-weight: 800;
        color: #0284C7;
        margin-top: 2px;
    }

    /* Kartu KPI Metrik Glassmorphism */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.70);
        backdrop-filter: blur(14px) saturate(150%);
        -webkit-backdrop-filter: blur(14px) saturate(150%);
        border: 1px solid rgba(255, 255, 255, 0.85);
        border-radius: 16px;
        padding: 0.95rem 1.05rem;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04);
        transition: all 0.22s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        background: rgba(255, 255, 255, 0.88);
        box-shadow: 0 10px 26px rgba(2, 132, 199, 0.10);
    }
    div[data-testid="stMetricLabel"] {
        color: #64748B !important;
        font-weight: 600 !important;
        font-size: 0.78rem !important;
    }
    div[data-testid="stMetricValue"] {
        color: #0F172A !important;
        font-weight: 800 !important;
        font-size: 1.5rem !important;
    }

    /* Grid 5 Kartu Fakultas Glassmorphism */
    .fak-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 12px;
        margin-bottom: 1.4rem;
    }
    .ocw-card {
        background: rgba(255, 255, 255, 0.70);
        backdrop-filter: blur(14px) saturate(150%);
        -webkit-backdrop-filter: blur(14px) saturate(150%);
        border: 1px solid rgba(255, 255, 255, 0.85);
        border-radius: 16px;
        padding: 1rem 1.05rem;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 132px;
        transition: all 0.22s ease;
    }
    .ocw-card:hover {
        transform: translateY(-4px);
        background: rgba(255, 255, 255, 0.90);
        border-color: rgba(125, 211, 252, 0.8);
        box-shadow: 0 12px 26px rgba(2, 132, 199, 0.12);
    }
    .ocw-card-abbr {
        color: #0284C7;
        font-weight: 800;
        font-size: 0.95rem;
    }
    .ocw-card-sub {
        color: #64748B;
        font-size: 0.71rem;
        line-height: 1.3;
        margin-top: 2px;
        margin-bottom: 8px;
    }
    .ocw-card-ipk {
        font-size: 1.3rem;
        font-weight: 800;
        color: #0F172A;
    }
    .ocw-card-footer {
        border-top: 1px solid rgba(226, 232, 240, 0.7);
        margin-top: 8px;
        padding-top: 6px;
        font-size: 0.75rem;
        color: #0284C7;
        font-weight: 600;
    }

    /* Bingkai Glass untuk Chart & Dataframe */
    div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"] {
        background: rgba(255, 255, 255, 0.68);
        backdrop-filter: blur(16px) saturate(150%);
        -webkit-backdrop-filter: blur(16px) saturate(150%);
        border: 1px solid rgba(255, 255, 255, 0.88);
        border-radius: 18px;
        padding: 0.6rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.04);
    }

    /* Kartu Status Mahasiswa Glass */
    .status-card {
        background: rgba(255, 255, 255, 0.75);
        backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.9);
        border-left: 4px solid #0284C7;
        border-radius: 16px;
        padding: 1.15rem 1.35rem;
        margin-bottom: 1rem;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04);
    }

    /* Form & Tabs Glassmorphism */
    div[data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.74);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.9);
        border-radius: 18px;
        padding: 1.35rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.04);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: rgba(226, 232, 240, 0.65);
        backdrop-filter: blur(10px);
        padding: 4px;
        border-radius: 13px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 7px 16px;
        font-weight: 600;
        font-size: 0.86rem;
        color: #475569;
        transition: all 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(255, 255, 255, 0.92) !important;
        color: #0284C7 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0284C7, #0077B6);
        border: none;
        color: white;
        border-radius: 11px;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.22);
        transition: all 0.2s ease;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(2, 132, 199, 0.30);
    }
    /* ==========================================
       RESPONSIVE DESIGN UNTUK LAYAR HP (MOBILE)
       ========================================== */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 2.2rem !important;
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
        }

        /* Hero Banner menumpuk vertikal di HP agar judul tidak terpotong per suku kata */
        .uns-hero {
            flex-direction: column !important;
            align-items: flex-start !important;
            padding: 1.25rem 1.2rem !important;
            gap: 0.9rem !important;
        }
        .uns-hero h1 {
            font-size: 1.32rem !important;
            line-height: 1.3 !important;
        }
        .uns-hero p {
            font-size: 0.82rem !important;
        }

        /* Widget kanan hero melebar penuh di bawah deskripsi */
        .hero-widget {
            width: 100% !important;
            min-width: unset !important;
            display: flex !important;
            justify-content: space-between !important;
            align-items: center !important;
            padding: 0.75rem 1rem !important;
        }

        /* Grid 5 Kartu Fakultas otomatis jadi 2 kolom di HP */
        .fak-grid {
            grid-template-columns: repeat(2, 1fr) !important;
            gap: 10px !important;
        }
        .ocw-card {
            min-height: 118px !important;
            padding: 0.85rem !important;
        }

        /* Kartu KPI Metrik lebih ringkas di HP */
        div[data-testid="stMetricValue"] {
            font-size: 1.25rem !important;
        }
    }
    /* Transisi fade singkat 0.12s & langsung kunci tombol agar tidak bisa diklik ganda */
    [data-stale="true"] {
        opacity: 0 !important;
        pointer-events: none !important;
        transition: opacity 0.12s ease-out !important;
    }

    /* Percepat animasi masuk halaman baru agar terasa responsif */
    .block-container {
        animation: fadeSlideUp 0.18s ease-out !important;
    }
</style>
""", unsafe_allow_html=True)

# Konfigurasi Global Plotly agar Tanpa Tombol Mengganggu
PLOTLY_CFG = {"displayModeBar": False}

# ==========================================
# 2. KONEKSI & FUNGSI DATABASE MARIADB
# ==========================================
# ==========================================
# 2. KONEKSI & FUNGSI DATABASE MARIADB
# ==========================================
ADMIN_CREDENTIALS = {
    "admin": "admin123",
    "operator": "uns2026"
}

def get_connection():
    if "mysql" in st.secrets:
        return mysql.connector.connect(
            host=st.secrets["mysql"]["host"],
            port=int(st.secrets["mysql"].get("port", 4000)),
            user=st.secrets["mysql"]["user"],
            password=st.secrets["mysql"]["password"],
            database=st.secrets["mysql"]["database"],
            use_pure=True,
            ssl_disabled=False,
            ssl_verify_cert=False
        )
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="db_pendaftaran_wisuda"
    )
@st.cache_data(ttl=30, show_spinner=False)
def run_query(query, params=None):
    conn = get_connection()
    try:
        df = pd.read_sql(query, conn, params=params)
        return df
    finally:
        conn.close()

def execute_sql(query, params=None):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        conn.commit()
        return True, "Berhasil diproses!"
    except Error as e:
        conn.rollback()
        return False, f"Gagal: {e}"
    finally:
        cursor.close()
        conn.close()

def delete_record_cascade(table_name, pk_col, pk_val, cascade=True):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if cascade:
            if table_name == "mahasiswa":
                cursor.execute("""
                    DELETE i FROM ijazah i
                    JOIN yudisium y ON i.id_yudisium = y.id_yudisium
                    WHERE y.nim = %s
                """, (pk_val,))
                cursor.execute("""
                    DELETE pw FROM pendaftaran_wisuda pw
                    JOIN yudisium y ON pw.id_yudisium = y.id_yudisium
                    WHERE y.nim = %s
                """, (pk_val,))
                cursor.execute("DELETE FROM yudisium WHERE nim = %s", (pk_val,))
            elif table_name == "yudisium":
                cursor.execute("DELETE FROM ijazah WHERE id_yudisium = %s", (pk_val,))
                cursor.execute("DELETE FROM pendaftaran_wisuda WHERE id_yudisium = %s", (pk_val,))
            elif table_name == "prodi":
                cursor.execute("""
                    DELETE i FROM ijazah i
                    JOIN yudisium y ON i.id_yudisium = y.id_yudisium
                    JOIN mahasiswa m ON y.nim = m.nim
                    WHERE m.id_prodi = %s
                """, (pk_val,))
                cursor.execute("""
                    DELETE pw FROM pendaftaran_wisuda pw
                    JOIN yudisium y ON pw.id_yudisium = y.id_yudisium
                    JOIN mahasiswa m ON y.nim = m.nim
                    WHERE m.id_prodi = %s
                """, (pk_val,))
                cursor.execute("""
                    DELETE y FROM yudisium y
                    JOIN mahasiswa m ON y.nim = m.nim
                    WHERE m.id_prodi = %s
                """, (pk_val,))
                cursor.execute("DELETE FROM mahasiswa WHERE id_prodi = %s", (pk_val,))

        cursor.execute(f"DELETE FROM {table_name} WHERE {pk_col} = %s", (pk_val,))
        conn.commit()
        st.cache_data.clear()
        return True, f"Data `{pk_val}` pada tabel `{table_name}` berhasil dihapus!"
    except Error as e:
        conn.rollback()
        return False, f"Gagal menghapus: {e}"
    finally:
        cursor.close()
        conn.close()

def trigger_action_feedback(message, celebration="balloons"):
    st.toast(message, icon="✅")
    if celebration == "balloons":
        st.balloons()
    elif celebration == "snow":
        st.snow()
    time.sleep(1.1)
    st.rerun()

def generate_sql_dump():
    conn = get_connection()
    cursor = conn.cursor()
    tables = ["fakultas", "prodi", "agama", "mahasiswa", "yudisium", "pendaftaran_wisuda", "ijazah"]
    dump = [
        "-- BACKUP DATABASE WISUDA UNS",
        f"-- Waktu Backup: {datetime.datetime.now()}",
        "CREATE DATABASE IF NOT EXISTS db_pendaftaran_wisuda;",
        "USE db_pendaftaran_wisuda;\n",
        "SET FOREIGN_KEY_CHECKS = 0;\n"
    ]
    for tbl in tables:
        cursor.execute(f"SHOW CREATE TABLE {tbl}")
        create_stmt = cursor.fetchone()[1]
        dump.append(f"DROP TABLE IF EXISTS `{tbl}`;")
        dump.append(f"{create_stmt};\n")

        cursor.execute(f"SELECT * FROM {tbl}")
        rows = cursor.fetchall()
        if rows:
            cols = [desc[0] for desc in cursor.description]
            col_names = ", ".join([f"`{c}`" for c in cols])
            vals_list = []
            for r in rows:
                formatted = []
                for val in r:
                    if val is None:
                        formatted.append("NULL")
                    elif isinstance(val, (int, float)):
                        formatted.append(str(val))
                    else:
                        escaped = str(val).replace("'", "''")
                        formatted.append(f"'{escaped}'")
                vals_list.append(f"({', '.join(formatted)})")
            dump.append(f"INSERT INTO `{tbl}` ({col_names}) VALUES\n" + ",\n".join(vals_list) + ";\n")
    dump.append("SET FOREIGN_KEY_CHECKS = 1;")
    cursor.close()
    conn.close()
    return "\n".join(dump)

# ==========================================
# 3. STATE AUTENTIKASI (GUEST / MAHASISWA / ADMIN)
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.user_id = None
    st.session_state.user_name = None

if "menu_aktif" not in st.session_state:
    st.session_state.menu_aktif = "1. Dashboard & Visualisasi"

if not st.session_state.logged_in:
    daftar_menu = [
        ("1. Dashboard & Visualisasi", "⌂   Beranda & Statistik"),
        ("Login Portal", "→   Login Akun")
    ]
elif st.session_state.role == "mahasiswa":
    daftar_menu = [
        ("1. Dashboard & Visualisasi", "⌂   Beranda & Statistik"),
        ("3. Alur Mahasiswa (Biodata, Yudisium & Daftar)", "✎   Portal Mahasiswa")
    ]
else:
    daftar_menu = [
        ("1. Dashboard & Visualisasi", "⌂   Beranda & Statistik"),
        ("2. Data Master (Fakultas, Prodi, Agama)", "▤   Data Master"),
        ("4. Alur Admin (Verifikasi, Ijazah & Toga)", "☑   Verifikasi & Ijazah"),
        ("5. Kelola Data", "☷   Manajemen Data"),
        ("6. Backup & Recovery Database", "⇩   Backup & Recovery")
    ]

valid_keys = [k for k, _ in daftar_menu]
if st.session_state.menu_aktif not in valid_keys:
    st.session_state.menu_aktif = "1. Dashboard & Visualisasi"

# ==========================================
# 4. SIDEBAR GLASSMORPHISM DENGAN LOGO UNS
# ==========================================
with st.sidebar:
    if LOGO_DATA_URI:
        logo_html = f'<img src="{LOGO_DATA_URI}" style="width:40px; height:40px; object-fit:contain;">'
    else:
        logo_html = """<div style="width:40px; height:40px; border-radius:50%; background:linear-gradient(135deg,#0077B6,#0284C7); display:flex; align-items:center; justify-content:center; color:#FACC15; font-weight:800; font-size:0.78rem; border:2px solid #BAE6FD;">UNS</div>"""

    st.markdown(f"""
<div style="display:flex; align-items:center; gap:11px; padding: 0.2rem 0.2rem 1rem 0.2rem; border-bottom: 1px solid rgba(226, 232, 240, 0.7); margin-bottom: 0.8rem;">
    {logo_html}
    <div>
        <div style="font-weight:800; font-size:1.05rem; color:#0F172A; letter-spacing:0.2px;">WISUDA UNS</div>
        <div style="font-size:0.71rem; color:#64748B; font-weight:500;">Universitas Sebelas Maret</div>
    </div>
</div>
""", unsafe_allow_html=True)

    if st.session_state.logged_in:
        badge_role = "ADMIN BIRO" if st.session_state.role == "admin" else f"NIM: {st.session_state.user_id}"
        st.markdown(f"""
<div style="background:rgba(255,255,255,0.68); backdrop-filter:blur(10px); border:1px solid rgba(255,255,255,0.9); border-radius:12px; padding:0.65rem 0.85rem; margin-bottom:0.85rem;">
    <div style="font-size:0.68rem; font-weight:700; color:#0284C7; letter-spacing:0.4px;">{badge_role}</div>
    <div style="font-size:0.84rem; font-weight:700; color:#0F172A; margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{st.session_state.user_name}</div>
</div>
""", unsafe_allow_html=True)

    for key_menu, label_menu in daftar_menu:
        is_selected = (st.session_state.menu_aktif == key_menu)
        if st.button(
            label_menu,
            key=f"nav_{key_menu}",
            use_container_width=True,
            type="primary" if is_selected else "secondary"
        ):
            st.session_state.menu_aktif = key_menu
            st.rerun()

    if st.session_state.logged_in:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.divider()
        st.markdown('<div class="signout-box">', unsafe_allow_html=True)
        if st.button("⏻  Sign Out", key="btn_signout", use_container_width=True):
            st.toast("Berhasil keluar dari akun.", icon="👋")
            st.session_state.logged_in = False
            st.session_state.role = None
            st.session_state.user_id = None
            st.session_state.user_name = None
            st.session_state.menu_aktif = "1. Dashboard & Visualisasi"
            st.cache_data.clear()
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

menu = st.session_state.menu_aktif

# ==========================================
# HERO BANNER PORTAL WISUDA UNS
# ==========================================
banner_info = {
    "1. Dashboard & Visualisasi": (
        "Portal Statistik Publik • Universitas Sebelas Maret",
        "Selamat Datang di <span>WISUDA UNS!</span>",
        "Pantau rekapitulasi kelulusan yudisium, rata-rata IPK lulusan tiap fakultas, dan statistik pendaftaran wisuda periode 2026.",
        "Periode Wisuda", "2026 / Genap"
    ),
    "Login Portal": (
        "Autentikasi Pengguna • Single Access",
        "Masuk ke <span>Portal WISUDA UNS</span>",
        "Silakan pilih peran akun Anda (Mahasiswa Calon Wisudawan atau Admin Biro Akademik) untuk mengakses layanan penuh.",
        "Akses Sistem", "Terproteksi"
    ),
    "2. Data Master (Fakultas, Prodi, Agama)": (
        "Panel Admin • Referensi Akademik",
        "Direktori <span>Fakultas & Program Studi</span>",
        "Kelola struktur fakultas aktif, jenjang pendidikan, gelar akademik lulusan, dan data referensi kependudukan.",
        "Hak Akses", "Administrator"
    ),
    "3. Alur Mahasiswa (Biodata, Yudisium & Daftar)": (
        "Layanan Mandiri Calon Wisudawan",
        "Portal Registrasi <span>Yudisium & Wisuda</span>",
        "Perbarui biodata pribadi, ajukan data SK Yudisium beserta nilai IPK akhir, dan daftar wisuda secara daring.",
        "Mahasiswa Aktif", st.session_state.user_id if st.session_state.user_id else "-"
    ),
    "4. Alur Admin (Verifikasi, Ijazah & Toga)": (
        "Panel Admin • Validasi & Kelulusan",
        "Verifikasi Berkas & <span>Penerbitan Ijazah</span>",
        "ACC atau tolak pendaftaran wisuda, konfirmasi pelunasan administrasi, ukuran toga, serta terbitkan nomor seri ijazah.",
        "Hak Akses", "Administrator"
    ),
    "5. Kelola Data": (
        "Panel Admin • Pemeliharaan Database",
        "Manajemen Tabel <span>db_pendaftaran_wisuda</span>",
        "Ubah atau hapus rekaman data pada tabel master maupun tabel transaksi wisuda secara aman.",
        "Hak Akses", "Administrator"
    ),
    "6. Backup & Recovery Database": (
        "Panel Admin • Keamanan Data",
        "Pencadangan <span>Skrip SQL Lengkap</span>",
        "Ekspor seluruh struktur tabel beserta data relasional ke dalam berkas SQL siap pakai.",
        "Format Ekspor", ".SQL / .ZIP"
    )
}

pill_txt, hero_title, hero_desc, w_label, w_val = banner_info[menu]
if menu != "Login Portal":
    st.markdown(f"""
    <div class="uns-hero">
    <div>
    <div class="uns-pill">{pill_txt}</div>
    <h1>{hero_title}</h1>
    <p>{hero_desc}</p>
    </div>
    <div class="hero-widget">
    <div class="hero-widget-label">{w_label}</div>
    <div class="hero-widget-val">{w_val}</div>
    <div style="font-size:0.74rem; color:#16A34A; font-weight:600; margin-top:4px;">● Terhubung MariaDB</div>
    </div>
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# HALAMAN LOGIN MODERN GLASSMORPHISM (MAHASISWA & ADMIN)
# ==========================================
if menu == "Login Portal":
    st.markdown("""
    <style>
        section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {
            display: none !important;
        }
        .block-container {
            padding-top: 2.2rem !important;
            max-width: 1120px !important;
        }
        .stApp {
            background:
                radial-gradient(circle at 20% 25%, rgba(56, 189, 248, 0.24) 0%, transparent 42%),
                radial-gradient(circle at 80% 75%, rgba(250, 204, 21, 0.18) 0%, transparent 40%),
                radial-gradient(circle at 75% 20%, rgba(16, 185, 129, 0.15) 0%, transparent 38%),
                linear-gradient(135deg, #E0F2FE 0%, #F8FAFC 55%, #ECFDF5 100%) !important;
        }
        div[data-testid="stButton"] button[kind="tertiary"] {
            background: rgba(255, 255, 255, 0.55) !important;
            backdrop-filter: blur(12px) !important;
            border: 1px solid rgba(255, 255, 255, 0.85) !important;
            border-radius: 999px !important;
            padding: 0.35rem 1rem !important;
            color: #0F172A !important;
            font-weight: 600 !important;
            font-size: 0.82rem !important;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04) !important;
        }
        div[data-testid="stButton"] button[kind="tertiary"]:hover {
            background: rgba(255, 255, 255, 0.9) !important;
            color: #0284C7 !important;
            transform: translateX(-2px);
        }
        .stTabs [data-baseweb="tab-highlight"],
        .stTabs [data-baseweb="tab-border"] {
            display: none !important;
        }
        .stTabs [data-baseweb="tab-list"] {
            display: flex !important;
            gap: 6px !important;
            background: rgba(255, 255, 255, 0.52) !important;
            backdrop-filter: blur(18px) saturate(160%) !important;
            -webkit-backdrop-filter: blur(18px) saturate(160%) !important;
            border: 1.5px solid rgba(255, 255, 255, 0.88) !important;
            padding: 5px !important;
            border-radius: 16px !important;
            margin-bottom: 0.75rem !important;
            box-shadow: 0 8px 24px rgba(2, 132, 199, 0.06) !important;
        }
        .stTabs [data-baseweb="tab"] {
            flex: 1 !important;
            justify-content: center !important;
            border-radius: 12px !important;
            padding: 0.6rem 1rem !important;
            font-weight: 700 !important;
            font-size: 0.88rem !important;
            color: #475569 !important;
            background: transparent !important;
            border: none !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }
        .stTabs [data-baseweb="tab"]:hover {
            color: #0284C7 !important;
            background: rgba(255, 255, 255, 0.45) !important;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #0284C7, #0077B6) !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 14px rgba(2, 132, 199, 0.28) !important;
        }
        .stTabs [data-baseweb="tab-panel"] {
            animation: smoothTabFade 0.28s cubic-bezier(0.16, 1, 0.3, 1) !important;
            padding-top: 0 !important;
        }
        @keyframes smoothTabFade {
            from { opacity: 0; transform: translateY(6px) scale(0.99); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.62) !important;
            backdrop-filter: blur(22px) saturate(180%) !important;
            -webkit-backdrop-filter: blur(22px) saturate(180%) !important;
            border: 1.5px solid rgba(255, 255, 255, 0.92) !important;
            border-radius: 24px !important;
            padding: 1.75rem 1.65rem !important;
            box-shadow: 0 20px 45px rgba(2, 132, 199, 0.09), inset 0 1px 0 rgba(255,255,255,0.9) !important;
        }
        div[data-baseweb="input"] > div {
            background: rgba(255, 255, 255, 0.78) !important;
            border: 1px solid rgba(186, 230, 253, 0.9) !important;
            border-radius: 13px !important;
            transition: all 0.2s ease !important;
        }
        div[data-baseweb="input"] > div:focus-within {
            background: #FFFFFF !important;
            border-color: #0284C7 !important;
            box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.14) !important;
        }
    </style>
    """, unsafe_allow_html=True)

    col_l, col_mid, col_r = st.columns([1, 1.32, 1])
    with col_mid:
        if st.button("← Kembali ke Beranda", type="tertiary"):
            st.session_state.menu_aktif = "1. Dashboard & Visualisasi"
            st.rerun()

        logo_login = (
            f'<img src="{LOGO_DATA_URI}" style="width:62px; height:62px; object-fit:contain; filter:drop-shadow(0 4px 10px rgba(2,132,199,0.18)); margin-bottom:10px;">'
            if LOGO_DATA_URI else '<div style="font-size:2.4rem; margin-bottom:6px;">🎓</div>'
        )
        st.markdown(f"""
        <div style="text-align:center; background:rgba(255,255,255,0.62); backdrop-filter:blur(22px) saturate(180%); -webkit-backdrop-filter:blur(22px) saturate(180%); border:1.5px solid rgba(255,255,255,0.92); border-radius:24px; padding:1.5rem 1.3rem 1.25rem 1.3rem; margin:0.65rem 0 0.85rem 0; box-shadow:0 16px 36px rgba(2,132,199,0.08), inset 0 1px 0 rgba(255,255,255,0.9);">
            {logo_login}
            <div style="font-size:1.42rem; font-weight:800; color:#0F172A; letter-spacing:-0.3px;">Portal WISUDA UNS</div>
            <div style="font-size:0.82rem; color:#475569; margin-top:3px; font-weight:500;">Universitas Sebelas Maret • Layanan Kelulusan Terpadu</div>
        </div>
        """, unsafe_allow_html=True)

        tab_mhs_login, tab_adm_login = st.tabs(["Mahasiswa", "Administrator"])
st.markdown("""
        <style>
            [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none !important; }
            [data-baseweb="tab"]::after, [data-baseweb="tab"]::before { display: none !important; }
            [data-baseweb="tab"][aria-selected="true"] { border-bottom: none !important; }
        </style>
        """, unsafe_allow_html=True)
        with tab_mhs_login:
            with st.form("form_login_mahasiswa"):
                st.markdown("""
                <div style="margin-bottom:0.8rem;">
                    <div style="font-size:1.15rem; font-weight:800; color:#0F172A;">Masuk Calon Wisudawan</div>
                    <div style="font-size:0.81rem; color:#64748B; margin-top:2px;">Gunakan NIM dan Tanggal Lahir yang terdaftar di database akademik.</div>
                </div>
                """, unsafe_allow_html=True)
                in_nim = st.text_input("Nomor Induk Mahasiswa (NIM)", placeholder="Contoh: M001")
                in_tgl = st.date_input(
                    "Tanggal Lahir (Kata Sandi)",
                    value=datetime.date(2004, 1, 1),
                    min_value=datetime.date(1980, 1, 1),
                    max_value=datetime.date.today()
                )
                st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
                if st.form_submit_button("Masuk Portal Mahasiswa", type="primary", use_container_width=True):
                    with st.spinner("Memverifikasi akun mahasiswa..."):
                        df_cek = run_query(
                            "SELECT nim, nama FROM mahasiswa WHERE nim = %s AND tanggal_lahir = %s",
                            (in_nim.strip(), in_tgl)
                        )
                    if not df_cek.empty:
                        st.session_state.logged_in = True
                        st.session_state.role = "mahasiswa"
                        st.session_state.user_id = df_cek.iloc[0]["nim"]
                        st.session_state.user_name = df_cek.iloc[0]["nama"]
                        st.session_state.menu_aktif = "3. Alur Mahasiswa (Biodata, Yudisium & Daftar)"
                        st.toast(f"Selamat datang, {st.session_state.user_name}!", icon="🎓")
                        st.rerun()
                    else:
                        st.error("NIM atau Tanggal Lahir tidak cocok dengan data mahasiswa.")

            with st.expander("Belum punya akun mahasiswa? Daftar Akun Baru"):
                df_p_reg = run_query("SELECT id_prodi, CONCAT(nama_prodi, ' (', jenjang, ')') AS label FROM prodi")
                df_a_reg = run_query("SELECT * FROM agama")
                with st.form("form_reg_mhs_baru", clear_on_submit=True):
                    r_nim = st.text_input("NIM Baru", placeholder="Contoh: M062")
                    r_nama = st.text_input("Nama Lengkap")
                    r_nik = st.text_input("NIK (16 Digit)", max_chars=16)
                    r_prodi = st.selectbox("Program Studi", df_p_reg["label"].tolist())
                    r_agama = st.selectbox("Agama", df_a_reg["nama_agama"].tolist())
                    r_tmp = st.text_input("Tempat Lahir")
                    r_tgl = st.date_input("Tanggal Lahir (Password Login)", value=datetime.date(2004, 1, 1))
                    r_hp = st.text_input("No. HP")
                    r_email = st.text_input("Email")
                    r_alamat = st.text_input("Alamat Domisili")
                    if st.form_submit_button("Buat Akun Mahasiswa", type="primary", use_container_width=True):
                        if r_nim and r_nama and r_nik:
                            with st.spinner("Mendaftarkan akun baru..."):
                                id_p = int(df_p_reg.loc[df_p_reg["label"] == r_prodi, "id_prodi"].values[0])
                                id_a = int(df_a_reg.loc[df_a_reg["nama_agama"] == r_agama, "id_agama"].values[0])
                                ok, msg = execute_sql(
                                    """INSERT INTO mahasiswa (nim, id_prodi, id_agama, nik, nama, tempat_lahir, tanggal_lahir, alamat, no_hp, email)
                                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                                    (r_nim.strip(), id_p, id_a, r_nik.strip(), r_nama.strip(), r_tmp, r_tgl, r_alamat, r_hp, r_email)
                                )
                            if ok:
                                st.success("Akun berhasil dibuat! Silakan login menggunakan NIM & Tanggal Lahir Anda.")
                                trigger_action_feedback("Akun mahasiswa berhasil terdaftar!", "balloons")
                            else:
                                st.error(msg)
                        else:
                            st.warning("NIM, Nama Lengkap, dan NIK wajib diisi.")

        with tab_adm_login:
            with st.form("form_login_admin"):
                st.markdown("""
                <div style="margin-bottom:0.8rem;">
                    <div style="font-size:1.15rem; font-weight:800; color:#0F172A;">Masuk Administrator Biro</div>
                    <div style="font-size:0.81rem; color:#64748B; margin-top:2px;">Khusus petugas Biro Akademik untuk verifikasi berkas & penerbitan ijazah.</div>
                </div>
                """, unsafe_allow_html=True)
                in_user = st.text_input("Username Admin", placeholder="admin")
                in_pass = st.text_input("Password", type="password", placeholder="••••••••")
                st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
                if st.form_submit_button("Masuk Panel Admin", type="primary", use_container_width=True):
                    if in_user in ADMIN_CREDENTIALS and ADMIN_CREDENTIALS[in_user] == in_pass:
                        st.session_state.logged_in = True
                        st.session_state.role = "admin"
                        st.session_state.user_id = in_user
                        st.session_state.user_name = "Administrator Biro Akademik"
                        st.session_state.menu_aktif = "4. Alur Admin (Verifikasi, Ijazah & Toga)"
                        st.toast("Login Administrator berhasil!", icon="🛡️")
                        st.rerun()
                    else:
                        st.error("Username atau password admin salah.")
# ==========================================
# MENU 1: DASHBOARD & VISUALISASI
# ==========================================
elif menu == "1. Dashboard & Visualisasi":
    if not st.session_state.logged_in:
        st.info("Anda sedang melihat mode publik (Dashboard). Klik **→ Login Akun** di sidebar kiri untuk masuk sebagai Mahasiswa atau Admin.")

    df_mhs = run_query("SELECT * FROM mahasiswa")
    df_yud = run_query("SELECT * FROM yudisium")
    df_pw = run_query("SELECT * FROM pendaftaran_wisuda")
    df_ijz = run_query("SELECT * FROM ijazah")

    st.markdown("#### Ringkasan Akademik")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Mahasiswa", len(df_mhs))
    k2.metric("Lulus Yudisium", len(df_yud))
    k3.metric("Pendaftar Wisuda", len(df_pw))
    k4.metric("Ijazah Terbit", len(df_ijz))
    rata_ipk = df_yud["ipk_akhir"].mean() if not df_yud.empty else 0.0
    k5.metric("Rata-rata IPK", f"{rata_ipk:.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("#### Statistik IPK per Fakultas")
    df_fak_cards = run_query("""
        SELECT f.nama_fakultas, COUNT(DISTINCT m.nim) AS jml_mhs,
               COALESCE(ROUND(AVG(y.ipk_akhir), 2), 0) AS avg_ipk
        FROM fakultas f
        LEFT JOIN prodi p ON f.id_fakultas = p.id_fakultas
        LEFT JOIN mahasiswa m ON p.id_prodi = m.id_prodi
        LEFT JOIN yudisium y ON m.nim = y.nim
        GROUP BY f.id_fakultas, f.nama_fakultas
    """)

    singkatan_map = {
        "Fakultas Matematika dan Ilmu Pengetahuan Alam": "FMIPA",
        "Fakultas Ekonomi dan Bisnis": "FEB",
        "Fakultas Keguruan dan Ilmu Pendidikan": "FKIP",
        "Fakultas Teknik": "FT",
        "Fakultas Hukum": "FH"
    }

    card_items = []
    for _, row in df_fak_cards.iterrows():
        nama_lengkap = row["nama_fakultas"]
        abbr = singkatan_map.get(nama_lengkap, "".join([w[0] for w in nama_lengkap.split() if w[0].isupper()]))
        sub_nama = nama_lengkap.replace("Fakultas ", "")
        card_items.append(
            f'<div class="ocw-card">'
            f'<div><div class="ocw-card-abbr">{abbr}</div><div class="ocw-card-sub">{sub_nama}</div></div>'
            f'<div><div class="ocw-card-ipk">IPK {row["avg_ipk"]:.2f}</div>'
            f'<div class="ocw-card-footer">{row["jml_mhs"]} Mahasiswa</div></div>'
            f'</div>'
        )
    st.markdown(f'<div class="fak-grid">{"".join(card_items)}</div>', unsafe_allow_html=True)

    # Baris Grafik 1 (Palet Glass Pastel Cerulean & Emerald)
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.markdown("##### Sebaran Mahasiswa per Program Studi")
        df_prodi_chart = run_query("""
            SELECT p.nama_prodi AS Prodi, COUNT(m.nim) AS Jumlah
            FROM prodi p
            LEFT JOIN mahasiswa m ON p.id_prodi = m.id_prodi
            GROUP BY p.id_prodi, p.nama_prodi
            ORDER BY Jumlah DESC
        """)
        fig_prodi = px.bar(
            df_prodi_chart, x="Prodi", y="Jumlah", text="Jumlah",
            color="Jumlah",
            color_continuous_scale=["rgba(56, 189, 248, 0.72)", "rgba(2, 132, 199, 0.88)"]
        )
        fig_prodi.update_traces(
            textposition="outside",
            marker_cornerradius=10,
            marker_line_color="rgba(255, 255, 255, 0.9)",
            marker_line_width=1.5
        )
        fig_prodi.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            xaxis_title="",
            yaxis_title="Jumlah Mahasiswa",
            yaxis=dict(gridcolor="rgba(148, 163, 184, 0.16)"),
            margin=dict(t=24, b=16, l=16, r=16),
            height=330
        )
        st.plotly_chart(fig_prodi, use_container_width=True, config=PLOTLY_CFG)

    with c2:
        st.markdown("##### Perbandingan Rata-rata IPK Fakultas")
        df_fak_cards["Singkatan"] = df_fak_cards["nama_fakultas"].map(lambda x: singkatan_map.get(x, x))
        fig_ipk = px.bar(
            df_fak_cards.sort_values("avg_ipk"),
            x="avg_ipk", y="Singkatan", orientation="h", text="avg_ipk",
            color="avg_ipk",
            color_continuous_scale=["rgba(250, 204, 21, 0.78)", "rgba(16, 185, 129, 0.85)"]
        )
        fig_ipk.update_traces(
            textposition="outside",
            marker_cornerradius=10,
            marker_line_color="rgba(255, 255, 255, 0.9)",
            marker_line_width=1.5
        )
        fig_ipk.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            xaxis=dict(range=[0, 4.3], title="Rata-rata IPK", gridcolor="rgba(148, 163, 184, 0.16)"),
            yaxis_title="",
            margin=dict(t=24, b=16, l=16, r=16),
            height=330
        )
        st.plotly_chart(fig_ipk, use_container_width=True, config=PLOTLY_CFG)

    # Baris Grafik 2 (Donat Glass Merah–Kuning–Hijau + Tabel Lengkap)
    c3, c4 = st.columns([1, 1])
    with c3:
        st.markdown("##### Status Verifikasi Berkas")
        df_verif = run_query("""
            SELECT status_pendaftaran AS Status, COUNT(*) AS Total
            FROM pendaftaran_wisuda GROUP BY status_pendaftaran
        """)
        fig_verif = px.pie(
            df_verif, names="Status", values="Total", hole=0.60,
            color="Status",
            color_discrete_map={
                "Terverifikasi": "rgba(16, 185, 129, 0.84)",
                "Menunggu Verifikasi": "rgba(250, 204, 21, 0.86)",
                "Ditolak": "rgba(244, 63, 94, 0.84)"
            }
        )
        fig_verif.update_traces(
            marker=dict(line=dict(color="rgba(255, 255, 255, 0.95)", width=2.5)),
            textfont=dict(size=12, color="#0F172A")
        )
        fig_verif.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=15, b=15, l=15, r=15),
            height=300,
            legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center")
        )
        st.plotly_chart(fig_verif, use_container_width=True, config=PLOTLY_CFG)

    with c4:
        st.markdown("##### Status Pembayaran Wisuda")
        df_bayar = run_query("""
            SELECT status_pembayaran AS Status, COUNT(*) AS Total
            FROM pendaftaran_wisuda GROUP BY status_pembayaran
        """)
        fig_bayar = px.pie(
            df_bayar, names="Status", values="Total", hole=0.60,
            color="Status",
            color_discrete_map={
                "Lunas": "rgba(16, 185, 129, 0.84)",
                "Belum Lunas": "rgba(251, 191, 36, 0.84)"
            }
        )
        fig_bayar.update_traces(
            marker=dict(line=dict(color="rgba(255, 255, 255, 0.95)", width=2.5)),
            textfont=dict(size=12, color="#0F172A")
        )
        fig_bayar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=15, b=15, l=15, r=15),
            height=300,
            legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center")
        )
        st.plotly_chart(fig_bayar, use_container_width=True, config=PLOTLY_CFG)

    # Tabel Rekap Lebar Penuh agar Semua Kolom Terlihat Jelas Tanpa Terpotong
    st.markdown("##### Rekap Peserta Wisuda & Perolehan IPK")
    df_rekap = run_query("""
        SELECT m.nim AS NIM, m.nama AS `Nama Mahasiswa`, p.nama_prodi AS `Program Studi`,
               y.ipk_akhir AS IPK, pw.status_pembayaran AS Pembayaran, pw.status_pendaftaran AS `Status Verifikasi`
        FROM pendaftaran_wisuda pw
        JOIN yudisium y ON pw.id_yudisium = y.id_yudisium
        JOIN mahasiswa m ON y.nim = m.nim
        JOIN prodi p ON m.id_prodi = p.id_prodi
        ORDER BY y.ipk_akhir DESC
    """)
    st.dataframe(df_rekap, use_container_width=True, height=310, hide_index=True)

# ==========================================
# MENU 3: PORTAL MAHASISWA (KHUSUS ROLE MAHASISWA)
# ==========================================
elif menu == "3. Alur Mahasiswa (Biodata, Yudisium & Daftar)":
    if st.session_state.role != "mahasiswa":
        st.warning("Halaman ini khusus untuk akun Mahasiswa.")
        st.stop()

    nim_login = st.session_state.user_id

    df_me = run_query("""
        SELECT m.*, p.nama_prodi, p.jenjang, p.gelar, f.nama_fakultas, a.nama_agama
        FROM mahasiswa m
        JOIN prodi p ON m.id_prodi = p.id_prodi
        JOIN fakultas f ON p.id_fakultas = f.id_fakultas
        JOIN agama a ON m.id_agama = a.id_agama
        WHERE m.nim = %s
    """, (nim_login,))
    me = df_me.iloc[0]

    df_yud_me = run_query("SELECT * FROM yudisium WHERE nim = %s", (nim_login,))
    df_pw_me = run_query("""
        SELECT pw.*, i.no_seri_ijazah, i.no_transkrip, i.tanggal_terbit
        FROM pendaftaran_wisuda pw
        JOIN yudisium y ON pw.id_yudisium = y.id_yudisium
        LEFT JOIN ijazah i ON y.id_yudisium = i.id_yudisium
        WHERE y.nim = %s
    """, (nim_login,))

    st_yud_txt = f"Lulus (IPK {df_yud_me.iloc[0]['ipk_akhir']})" if not df_yud_me.empty else "Belum Input Yudisium"
    st_wis_txt = df_pw_me.iloc[0]["status_pendaftaran"] if not df_pw_me.empty else "Belum Mendaftar"
    st_ijz_txt = df_pw_me.iloc[0]["no_seri_ijazah"] if (not df_pw_me.empty and pd.notna(df_pw_me.iloc[0]["no_seri_ijazah"])) else "Belum Terbit"

    st.markdown(f"""
<div class="status-card">
    <div style="font-size:0.78rem; color:#64748B; font-weight:600;">{me['nama_fakultas']} • {me['nama_prodi']} ({me['jenjang']})</div>
    <div style="font-size:1.2rem; font-weight:800; color:#0F172A; margin:2px 0 8px 0;">{me['nama']} ({me['nim']})</div>
    <div style="display:flex; gap:24px; flex-wrap:wrap; font-size:0.84rem;">
        <div><b>Status Yudisium:</b> <span style="color:#0284C7;">{st_yud_txt}</span></div>
        <div><b>Status Wisuda:</b> <span style="color:#0284C7;">{st_wis_txt}</span></div>
        <div><b>No. Seri Ijazah:</b> <span style="color:#16A34A;">{st_ijz_txt}</span></div>
    </div>
</div>
""", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["1. Biodata Pribadi", "2. Pengajuan Yudisium", "3. Pendaftaran Wisuda"])

    with tab1:
        df_a = run_query("SELECT * FROM agama")
        with st.form("form_edit_biodata_mhs"):
            st.markdown("**Perbarui Data Kontak & Domisili Anda**")
            c1, c2 = st.columns(2)
            with c1:
                st.text_input("NIM (Tidak dapat diubah)", value=me["nim"], disabled=True)
                nama_in = st.text_input("Nama Lengkap", value=me["nama"])
                st.text_input("Program Studi", value=f"{me['nama_prodi']} ({me['jenjang']})", disabled=True)
                agama_list = df_a["nama_agama"].tolist()
                idx_agm = agama_list.index(me["nama_agama"]) if me["nama_agama"] in agama_list else 0
                agama_sel = st.selectbox("Agama", agama_list, index=idx_agm)
            with c2:
                tmp_lahir = st.text_input("Tempat Lahir", value=me["tempat_lahir"])
                tgl_lahir = st.date_input("Tanggal Lahir", value=me["tanggal_lahir"])
                no_hp = st.text_input("Nomor HP / WhatsApp", value=me["no_hp"])
                email = st.text_input("Email Aktif", value=me["email"])
                alamat = st.text_input("Alamat Domisili", value=me["alamat"])

            if st.form_submit_button("Simpan Perubahan Biodata", type="primary"):
                with st.spinner("Menyimpan perubahan biodata..."):
                    id_a = int(df_a.loc[df_a["nama_agama"] == agama_sel, "id_agama"].values[0])
                    ok, msg = execute_sql(
                        """UPDATE mahasiswa SET nama=%s, id_agama=%s, tempat_lahir=%s, tanggal_lahir=%s,
                           no_hp=%s, email=%s, alamat=%s WHERE nim=%s""",
                        (nama_in, id_a, tmp_lahir, tgl_lahir, no_hp, email, alamat, nim_login)
                    )
                if ok:
                    st.session_state.user_name = nama_in
                    st.success("Biodata berhasil diperbarui!")
                    trigger_action_feedback("Biodata pribadi berhasil diperbarui!", "snow")
                else:
                    st.error(msg)

    with tab2:
        if not df_yud_me.empty:
            y_row = df_yud_me.iloc[0]
            st.success("Data Yudisium Anda sudah tercatat di sistem.")
            st.dataframe(pd.DataFrame([{
                "No. SK Yudisium": y_row["no_sk_yudisium"],
                "Tanggal SK": y_row["tanggal_sk_yudisium"],
                "IPK Akhir": y_row["ipk_akhir"],
                "Judul Tugas Akhir": y_row["judul_tugas_akhir"]
            }]), use_container_width=True, hide_index=True)
        else:
            with st.form("form_yudisium_mhs", clear_on_submit=True):
                st.markdown("**Formulir Pengajuan Kelulusan Yudisium**")
                c1, c2, c3 = st.columns(3)
                no_sk = c1.text_input("Nomor SK Yudisium", placeholder="154/UN27.1/KM/2026")
                tgl_sk = c2.date_input("Tanggal SK Yudisium", value=datetime.date.today())
                ipk = c3.number_input("IPK Akhir", min_value=2.00, max_value=4.00, value=3.50, step=0.01)
                judul_ta = st.text_area("Judul Tugas Akhir / Skripsi")
                if st.form_submit_button("Ajukan Data Yudisium", type="primary"):
                    if no_sk and judul_ta:
                        with st.spinner("Mengirim data yudisium..."):
                            ok, msg = execute_sql(
                                """INSERT INTO yudisium (nim, no_sk_yudisium, tanggal_sk_yudisium, judul_tugas_akhir, ipk_akhir)
                                   VALUES (%s,%s,%s,%s,%s)""",
                                (nim_login, no_sk, tgl_sk, judul_ta, ipk)
                            )
                        if ok:
                            st.success("Data Yudisium berhasil diajukan!")
                            trigger_action_feedback("Data Yudisium berhasil dicatat!", "balloons")
                        else:
                            st.error(msg)
                    else:
                        st.warning("Nomor SK Yudisium dan Judul Tugas Akhir wajib diisi.")

    with tab3:
        if df_yud_me.empty:
            st.info("Anda harus mengisi data Yudisium pada tab sebelumnya terlebih dahulu sebelum mendaftar wisuda.")
        elif not df_pw_me.empty:
            pw_row = df_pw_me.iloc[0]
            st.info("Anda sudah terdaftar sebagai peserta wisuda. Perubahan status verifikasi dan pembayaran dilakukan oleh Admin Biro Akademik.")
            st.dataframe(pd.DataFrame([{
                "Tanggal Daftar": pw_row["tanggal_pendaftaran"],
                "Ukuran Toga": pw_row["ukuran_toga"],
                "Status Pembayaran": pw_row["status_pembayaran"],
                "Status Verifikasi": pw_row["status_pendaftaran"],
                "No. Seri Ijazah": pw_row["no_seri_ijazah"] if pd.notna(pw_row["no_seri_ijazah"]) else "-"
            }]), use_container_width=True, hide_index=True)
        else:
            id_yud_saya = int(df_yud_me.iloc[0]["id_yudisium"])
            with st.form("form_daftar_wisuda_mhs", clear_on_submit=True):
                st.markdown("**Formulir Pendaftaran Wisuda**")
                c1, c2 = st.columns(2)
                tgl_daftar = c1.date_input("Tanggal Pendaftaran", value=datetime.date.today())
                toga = c2.selectbox("Pilih Ukuran Toga", ["S", "M", "L", "XL", "XXL"], index=1)
                foto = st.text_input("Path File Foto Wisuda", value=f"foto/{nim_login}.jpg")
                if st.form_submit_button("Kirim Pendaftaran Wisuda", type="primary"):
                    with st.spinner("Mendaftarkan peserta wisuda..."):
                        ok, msg = execute_sql(
                            """INSERT INTO pendaftaran_wisuda (id_yudisium, tanggal_pendaftaran, ukuran_toga, file_foto_wisuda)
                               VALUES (%s,%s,%s,%s)""",
                            (id_yud_saya, tgl_daftar, toga, foto)
                        )
                    if ok:
                        st.success("Pendaftaran wisuda berhasil dikirim!")
                        trigger_action_feedback("Selamat! Pendaftaran wisuda Anda terkirim.", "balloons")
                    else:
                        st.error(msg)

# ==========================================
# MENU 2: DATA MASTER (KHUSUS ROLE ADMIN)
# ==========================================
elif menu == "2. Data Master (Fakultas, Prodi, Agama)":
    if st.session_state.role != "admin":
        st.error("Akses ditolak. Halaman ini khusus untuk Administrator.")
        st.stop()

    t1, t2, t3 = st.tabs(["Fakultas", "Program Studi", "Referensi Agama"])

    with t1:
        col_a, col_b = st.columns([1, 1.5])
        with col_a:
            with st.form("form_fakultas", clear_on_submit=True):
                st.markdown("**Tambah Fakultas Baru**")
                nama_fak = st.text_input("Nama Fakultas", placeholder="Contoh: Fakultas Kedokteran")
                if st.form_submit_button("Simpan Fakultas", type="primary"):
                    if nama_fak:
                        with st.spinner("Menyimpan fakultas..."):
                            ok, msg = execute_sql("INSERT INTO fakultas (nama_fakultas) VALUES (%s)", (nama_fak,))
                        if ok:
                            st.success("Fakultas baru berhasil ditambahkan!")
                            trigger_action_feedback("Fakultas berhasil disimpan!", "snow")
                        else:
                            st.error(msg)
        with col_b:
            st.dataframe(run_query("SELECT id_fakultas AS ID, nama_fakultas AS `Nama Fakultas` FROM fakultas"), use_container_width=True, hide_index=True)

    with t2:
        col_a, col_b = st.columns([1, 1.6])
        df_fak = run_query("SELECT * FROM fakultas")
        with col_a:
            with st.form("form_prodi", clear_on_submit=True):
                st.markdown("**Tambah Program Studi**")
                fak_map = dict(zip(df_fak["nama_fakultas"], df_fak["id_fakultas"]))
                pilih_fak = st.selectbox("Fakultas Induk", list(fak_map.keys()))
                nama_prodi = st.text_input("Nama Program Studi")
                jenjang = st.selectbox("Jenjang", ["D3", "D4", "S1", "S2", "S3"], index=2)
                gelar = st.text_input("Gelar Lulusan", placeholder="Contoh: S.Kom.")
                if st.form_submit_button("Simpan Prodi", type="primary"):
                    if nama_prodi and gelar:
                        with st.spinner("Menyimpan program studi..."):
                            ok, msg = execute_sql(
                                "INSERT INTO prodi (id_fakultas, nama_prodi, jenjang, gelar) VALUES (%s,%s,%s,%s)",
                                (fak_map[pilih_fak], nama_prodi, jenjang, gelar)
                            )
                        if ok:
                            st.success("Program studi berhasil ditambahkan!")
                            trigger_action_feedback("Program studi berhasil disimpan!", "snow")
                        else:
                            st.error(msg)
        with col_b:
            st.dataframe(run_query("""
                SELECT p.id_prodi AS ID, f.nama_fakultas AS Fakultas, p.nama_prodi AS Prodi, p.jenjang AS Jenjang, p.gelar AS Gelar
                FROM prodi p JOIN fakultas f ON p.id_fakultas = f.id_fakultas
            """), use_container_width=True, hide_index=True)

    with t3:
        col_a, col_b = st.columns([1, 1.5])
        with col_a:
            with st.form("form_agama", clear_on_submit=True):
                st.markdown("**Tambah Data Agama**")
                nama_agm = st.text_input("Nama Agama")
                if st.form_submit_button("Simpan Agama", type="primary"):
                    if nama_agm:
                        with st.spinner("Menyimpan data agama..."):
                            ok, msg = execute_sql("INSERT INTO agama (nama_agama) VALUES (%s)", (nama_agm,))
                        if ok:
                            st.success("Referensi agama berhasil ditambahkan!")
                            trigger_action_feedback("Data agama berhasil disimpan!", "snow")
                        else:
                            st.error(msg)
        with col_b:
            st.dataframe(run_query("SELECT id_agama AS ID, nama_agama AS `Nama Agama` FROM agama"), use_container_width=True, hide_index=True)

# ==========================================
# MENU 4: ALUR ADMIN (VERIFIKASI & IJAZAH)
# ==========================================
elif menu == "4. Alur Admin (Verifikasi, Ijazah & Toga)":
    if st.session_state.role != "admin":
        st.error("Akses ditolak. Halaman ini khusus untuk Administrator.")
        st.stop()

    tab_v1, tab_v2 = st.tabs(["Verifikasi Pendaftaran & Pembayaran", "Penerbitan Ijazah & Transkrip"])

    with tab_v1:
        df_list_pw = run_query("""
            SELECT pw.id_pendaftaran, m.nim, m.nama, p.nama_prodi, y.ipk_akhir,
                   pw.ukuran_toga, pw.status_pembayaran, pw.status_pendaftaran
            FROM pendaftaran_wisuda pw
            JOIN yudisium y ON pw.id_yudisium = y.id_yudisium
            JOIN mahasiswa m ON y.nim = m.nim
            JOIN prodi p ON m.id_prodi = p.id_prodi
            ORDER BY pw.id_pendaftaran DESC
        """)
        st.dataframe(df_list_pw, use_container_width=True, hide_index=True)

        if not df_list_pw.empty:
            with st.form("form_verif_admin"):
                st.markdown("**ACC / Update Status Verifikasi & Pembayaran**")
                opsi = [f"{r.id_pendaftaran} - {r.nim} ({r.nama})" for r in df_list_pw.itertuples()]
                pilih_pw = st.selectbox("Pilih Pendaftar", opsi)
                c1, c2, c3 = st.columns(3)
                st_verif = c1.selectbox("Status Verifikasi", ["Menunggu Verifikasi", "Terverifikasi", "Ditolak"])
                st_bayar = c2.selectbox("Status Pembayaran", ["Belum Lunas", "Lunas"])
                uk_toga = c3.selectbox("Koreksi Ukuran Toga", ["S", "M", "L", "XL", "XXL"])
                if st.form_submit_button("Simpan Perubahan Status", type="primary"):
                    with st.spinner("Memperbarui status verifikasi..."):
                        id_pw = int(pilih_pw.split(" - ")[0])
                        ok, msg = execute_sql(
                            """UPDATE pendaftaran_wisuda
                               SET status_pendaftaran=%s, status_pembayaran=%s, ukuran_toga=%s
                               WHERE id_pendaftaran=%s""",
                            (st_verif, st_bayar, uk_toga, id_pw)
                        )
                    if ok:
                        st.success("Status verifikasi & pembayaran diperbarui!")
                        trigger_action_feedback("Status verifikasi wisuda diperbarui!", "snow")
                    else:
                        st.error(msg)

    with tab_v2:
        df_siap_ijz = run_query("""
            SELECT y.id_yudisium, CONCAT(m.nim, ' - ', m.nama, ' (IPK ', y.ipk_akhir, ')') AS label
            FROM pendaftaran_wisuda pw
            JOIN yudisium y ON pw.id_yudisium = y.id_yudisium
            JOIN mahasiswa m ON y.nim = m.nim
            WHERE pw.status_pendaftaran = 'Terverifikasi'
              AND pw.status_pembayaran = 'Lunas'
              AND y.id_yudisium NOT IN (SELECT id_yudisium FROM ijazah)
        """)
        with st.form("form_terbit_ijazah", clear_on_submit=True):
            st.markdown("**Penerbitan Nomor Seri Ijazah & Transkrip**")
            if df_siap_ijz.empty:
                st.info("Tidak ada peserta terverifikasi & lunas yang menunggu penerbitan ijazah.")
                st.form_submit_button("Terbitkan Ijazah", disabled=True)
            else:
                sel_ijz = st.selectbox("Pilih Wisudawan Memenuhi Syarat", df_siap_ijz["label"].tolist())
                c1, c2, c3 = st.columns(3)
                no_ijz = c1.text_input("No. Seri Ijazah", placeholder="IJZ-UNS-2026-0021")
                no_trk = c2.text_input("No. Transkrip", placeholder="TRK-2026-0021")
                tgl_terbit = c3.date_input("Tanggal Terbit", value=datetime.date.today())
                if st.form_submit_button("Terbitkan Dokumen Kelulusan", type="primary"):
                    if no_ijz and no_trk:
                        with st.spinner("Menerbitkan ijazah & transkrip..."):
                            id_y = int(df_siap_ijz.loc[df_siap_ijz["label"] == sel_ijz, "id_yudisium"].values[0])
                            ok, msg = execute_sql(
                                "INSERT INTO ijazah (id_yudisium, no_seri_ijazah, tanggal_terbit, no_transkrip) VALUES (%s,%s,%s,%s)",
                                (id_y, no_ijz, tgl_terbit, no_trk)
                            )
                        if ok:
                            st.success("Ijazah & Transkrip resmi diterbitkan!")
                            trigger_action_feedback("Dokumen Ijazah berhasil diterbitkan!", "balloons")
                        else:
                            st.error(msg)
                    else:
                        st.warning("Nomor Seri Ijazah dan Nomor Transkrip wajib diisi.")

        st.markdown("**Daftar Ijazah & Transkrip Terbit**")
        st.dataframe(run_query("""
            SELECT i.id_ijazah AS ID, m.nim AS NIM, m.nama AS Nama, p.gelar AS Gelar,
                   i.no_seri_ijazah AS `No Seri Ijazah`, i.no_transkrip AS `No Transkrip`, i.tanggal_terbit AS `Tanggal Terbit`
            FROM ijazah i
            JOIN yudisium y ON i.id_yudisium = y.id_yudisium
            JOIN mahasiswa m ON y.nim = m.nim
            JOIN prodi p ON m.id_prodi = p.id_prodi
        """), use_container_width=True, hide_index=True)

# ==========================================
# MENU 5: KELOLA DATA (KHUSUS ROLE ADMIN)
# ==========================================
elif menu == "5. Kelola Data":
    if st.session_state.role != "admin":
        st.error("Akses ditolak. Halaman ini khusus untuk Administrator.")
        st.stop()

    tabel_pilih = st.selectbox("Pilih Tabel Database", [
        "mahasiswa", "yudisium", "pendaftaran_wisuda", "ijazah", "prodi", "fakultas", "agama"
    ])
    df_tbl = run_query(f"SELECT * FROM {tabel_pilih}")
    st.dataframe(df_tbl, use_container_width=True, hide_index=True)

    if not df_tbl.empty:
        pk_col = df_tbl.columns[0]
        with st.expander("Hapus Rekaman Data", expanded=True):
            pk_val = st.selectbox(f"Pilih nilai `{pk_col}` yang akan dihapus", df_tbl[pk_col].tolist())
            cascade_opt = st.checkbox(
                "Hapus beserta data turunannya (Yudisium / Pendaftaran Wisuda / Ijazah terkait) agar tidak error Foreign Key",
                value=True
            )
            if st.button("Hapus Permanen", type="primary"):
                with st.spinner(f"Menghapus data {pk_val}..."):
                    ok, msg = delete_record_cascade(tabel_pilih, pk_col, pk_val, cascade=cascade_opt)
                if ok:
                    st.success(msg)
                    trigger_action_feedback(msg, "snow")
                else:
                    st.error(msg)

# ==========================================
# MENU 6: BACKUP & RECOVERY (KHUSUS ROLE ADMIN)
# ==========================================
elif menu == "6. Backup & Recovery Database":
    if st.session_state.role != "admin":
        st.error("Akses ditolak. Halaman ini khusus untuk Administrator.")
        st.stop()

    st.subheader("Ekspor & Unduh Skrip SQL")
    sql_text = generate_sql_dump()
    st.download_button(
        label="⇩ Download File Backup (.SQL)",
        data=sql_text,
        file_name=f"backup_db_pendaftaran_wisuda_{datetime.date.today()}.sql",
        mime="text/plain",
        type="primary"
    )
    with st.expander("Pratinjau Isi Skrip SQL Backup"):
        st.code(sql_text[:3000] + "\n\n-- ... (terpotong untuk pratinjau) ...", language="sql")
