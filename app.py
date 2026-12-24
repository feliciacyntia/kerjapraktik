"""
Dashboard IPM vs Indeks Keparahan Kemiskinan (P2)
27 kabupaten/kota Jawa Barat, 2020–2025 — sumber: BPS Provinsi Jawa Barat.

Tiga halaman: Ringkasan · Analisis Hubungan · Eksplorasi Wilayah.
Jalankan:  streamlit run app.py
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ─────────────────────────────────────────────────────────────────────────────
# Konfigurasi
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IPM vs P2 Jawa Barat",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="auto",
)

# Data master dicari di folder `dataset/` (sejajar dengan folder dashboard dan notebook),
# lalu di `data/` di dalam folder aplikasi (untuk deploy di Streamlit Cloud).
_HERE = Path(__file__).resolve().parent
_CANDIDATES = [
    _HERE.parent.parent / "dataset" / "master_ipm_p2_jabar.csv",
    _HERE / "data" / "master_ipm_p2_jabar.csv",
]
DATA_PATH = next((p for p in _CANDIDATES if p.exists()), _CANDIDATES[0])
DEFAULT_YEAR = 2025
ALL_LABEL = "Semua kabupaten/kota"
PAGES = ["Ringkasan", "Analisis Hubungan", "Eksplorasi Wilayah"]

INK = "#1E2B25"
MUTED = "#5E6B64"
GRID = "#E3E6DD"
# Warna indikator (identitas IPM/P2, dipakai di teks & grafik tren)
IPM_C = "#1F6391"   # biru  → IPM
P2_C = "#86507F"    # ungu  → P2
# Warna penilaian: hijau = lebih baik/membaik, merah = lebih buruk/memburuk (status & perubahan)
OK_C = "#268769"
BAD_C = "#A04130"
WARN_C = "#BF801E"
TINGKAT_C = "#7483BA"  # sian → status Berkembang (sengaja beda dari biru IPM)
SEL_C = "#475569"      # abu tua → penanda tahun terpilih (netral)

STATUSES = ["Unggul", "Waspada kemiskinan", "Berkembang", "Prioritas Utama"]
STATUS_COLORS = {
    "Unggul": OK_C,
    "Waspada kemiskinan": WARN_C,
    "Berkembang": TINGKAT_C,
    "Prioritas Utama": BAD_C,
}
STATUS_SYMBOLS = {"Unggul": "circle", "Waspada kemiskinan": "diamond", "Berkembang": "square", "Prioritas Utama": "triangle-up"}
STATUS_DESC = {
    "Unggul": "IPM ≥ rata-rata & P2 ≤ rata-rata",
    "Waspada kemiskinan": "IPM ≥ rata-rata & P2 > rata-rata",
    "Berkembang": "IPM < rata-rata & P2 ≤ rata-rata",
    "Prioritas Utama": "IPM < rata-rata & P2 > rata-rata",
}
STATUS_ARTI = {
    "Unggul": "IPM dan kemiskinannya sama-sama lebih baik dari rata-rata",
    "Waspada kemiskinan": "IPM-nya sudah di atas rata-rata, tetapi kemiskinannya masih lebih parah",
    "Berkembang": "kemiskinannya tidak lebih parah dari rata-rata, tinggal IPM-nya yang perlu dikejar",
    "Prioritas Utama": "IPM-nya tertinggal dan kemiskinannya juga lebih parah, jadi perlu didahulukan",
}
FONT = "'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif"

# ─────────────────────────────────────────────────────────────────────────────
# Gaya (CSS)
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,400;9..144,600&display=swap');
:where(html, body, .stApp, .stApp *:not([data-testid="stIconMaterial"]):not([class*="material"]):not(code):not(pre)) {{ font-family: {FONT} !important; }}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {{ font-size: 1.7rem !important; line-height: 1.2 !important; white-space: normal !important; overflow: visible !important; text-overflow: clip !important; font-weight: 700 !important; }}
[data-testid="stMetricLabel"] p {{ font-size: .9rem !important; font-weight: 600 !important; color: {INK} !important; }}
.maplibregl-ctrl-attrib, .mapboxgl-ctrl-attrib, .maplibregl-ctrl-bottom-right, .mapboxgl-ctrl-bottom-right {{ display: none !important; }}
.block-container {{ padding-top: 3.6rem; padding-bottom: 3rem; max-width: 1240px; }}
#MainMenu, footer {{ visibility: hidden; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 14px; }}

section[data-testid="stSidebar"] {{ background: #EFF2EA; border-right: 1px solid {GRID}; }}
section[data-testid="stSidebar"] .stButton button, section[data-testid="stSidebar"] .stButton button > div {{ justify-content: flex-start !important; text-align: left; }}
.sb-brand {{ font-size: 1.02rem; font-weight: 700; color: {INK}; line-height: 1.3; margin: -8px 0 10px; }}
.sb-label {{ font-size: .7rem; letter-spacing: .1em; text-transform: uppercase; color: {MUTED}; font-weight: 600; margin: 14px 0 4px; }}
.sb-info {{ font-size: .78rem; color: {MUTED}; line-height: 1.6; margin-top: 18px; padding-top: 12px; border-top: 1px solid {GRID}; }}
.mini {{ padding: 8px 0 10px; border-bottom: 1px solid {GRID}; }}
.mini:last-child {{ border-bottom: none; }}
.mini .k {{ font-size: .74rem; letter-spacing: .06em; text-transform: uppercase; color: {MUTED}; }}
.mini .v {{ font-size: 1.25rem; font-weight: 700; color: {INK}; line-height: 1.3; }}
.mini .s {{ font-size: .84rem; color: {MUTED}; }}
.crumb {{ font-size: .78rem; color: {MUTED}; margin: 0 0 2px; }}

.hero {{ border-radius: 16px; padding: 22px 26px; margin: 6px 0 4px; border-left: 5px solid #1F5A46;
  background: linear-gradient(90deg, rgba(31,90,70,.07), rgba(255,255,255,0) 70%); }}
.eyebrow {{ font-size: .74rem; letter-spacing: .08em; text-transform: uppercase; color: {MUTED}; }}
.hero h1, .page-h {{ font-family: 'Fraunces', Georgia, serif !important; font-weight: 600; color: {INK}; letter-spacing: -.01em; }}
.hero h1 {{ font-size: clamp(1.6rem, 3vw, 2.2rem); line-height: 1.15; margin: .3rem 0 .6rem; padding: 0; }}
.hero p, .intro {{ font-size: 1rem; line-height: 1.65; max-width: 920px; margin: 0 0 .55rem; color: {INK}; }}
.hero p:last-child {{ margin-bottom: 0; }}
.ipm-t {{ color: {IPM_C}; }} .p2-t {{ color: {P2_C}; }}
.page-h {{ font-size: clamp(1.4rem, 2.6vw, 1.9rem); line-height: 1.2; margin: .4rem 0 .35rem; }}

.section-h {{ font-size: 1.2rem; font-weight: 700; color: {INK}; margin: 1.6rem 0 .15rem; }}
.note {{ font-size: .86rem; color: {MUTED}; margin: 0 0 .6rem; line-height: 1.55; }}
.body {{ font-size: .93rem; line-height: 1.65; color: {INK}; }}
.big {{ font-family: 'Fraunces', Georgia, serif; font-size: 2.3rem; line-height: 1.05; font-weight: 600; }}
.soft {{ font-size: .84rem; line-height: 1.6; padding: 10px 12px; border-radius: 10px; background: rgba(100,116,139,.08); color: {INK}; }}
.caveat {{ font-size: .84rem; line-height: 1.55; padding: 10px 12px; border-radius: 10px; background: rgba(191,128,30,.09); color: {INK}; }}
.pill {{ display: inline-block; font-size: .8rem; font-weight: 600; padding: 3px 10px; border-radius: 999px; }}

.prio-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 8px; margin-top: 6px; }}
.prio-item {{ border: 1px solid {GRID}; border-left: 4px solid {BAD_C}; border-radius: 10px; padding: 8px 10px; background: #fff; }}
.prio-item b {{ font-size: .9rem; color: {INK}; }}
.prio-item div {{ font-size: .8rem; color: {MUTED}; }}
.insight {{ display: flex; gap: 12px; align-items: flex-start; margin: 0 0 10px; }}
.insight .n {{ flex: 0 0 28px; height: 28px; border-radius: 50%; background: rgba(31,90,70,.12); color: {IPM_C};
  font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: .9rem; }}
.insight .t {{ font-size: .95rem; line-height: 1.6; color: {INK}; }}
.k-lab {{ font-size: .74rem; letter-spacing: .06em; text-transform: uppercase; color: {MUTED}; }}
.next {{ font-size: 1rem; line-height: 1.6; color: {INK}; max-width: 820px; margin: 2.4rem 0 .7rem; padding-top: 1.2rem; border-top: 1px solid {GRID}; }}
.picked {{ font-size: .88rem; line-height: 1.55; color: {INK}; margin-top: 12px; padding: 10px 12px; border-radius: 10px; background: rgba(31,90,70,.08); }}
.chg .h {{ font-weight: 700; font-size: .95rem; margin: 0 0 4px; }}
.chg .row {{ display: flex; justify-content: space-between; gap: 12px; font-size: .88rem; color: {INK}; padding: 4px 6px; border-bottom: 1px solid {GRID}; }}
.chg .row:last-child {{ border-bottom: none; }}
.chg .row.hl {{ background: rgba(31,90,70,.10); border-radius: 6px; }}
.foot {{ font-size: .84rem; color: {INK}; line-height: 1.7; }}
.foot .m {{ color: {MUTED}; font-size: .74rem; }}
.hero h1, .hero h1 *, .page-h, .section-h, .big, .sb-brand {{ font-family: 'Fraunces', Georgia, serif !important; font-weight: 600 !important; }}
</style>
""",
    unsafe_allow_html=True,
)


# ─────────────────────────────────────────────────────────────────────────────
# Data
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data(src) -> pd.DataFrame:
    df = pd.read_csv(src, dtype={"kode_kabupaten_kota": str})
    latlon = df["koordinat"].astype(str).str.split(",", expand=True)
    df["lat"] = pd.to_numeric(latlon[0], errors="coerce")
    df["lon"] = pd.to_numeric(latlon[1], errors="coerce")
    df["tahun"] = df["tahun"].astype(int)
    df["tanggal"] = pd.to_datetime(df["tanggal"], format="%Y-%m-%d")
    # status dihitung di dataset master; di sini hanya label tampilannya yang diganti
    df["status"] = df["status_wilayah"].replace({"Tertinggal ganda": "Prioritas Utama", "Kejar IPM": "Berkembang"})
    df["nama_pendek"] = df["nama_label"].str.replace(r"^Kab\.\s*", "", regex=True).str.replace(r"^Kota\s+", "Kt. ", regex=True)
    return df


def validate(df: pd.DataFrame) -> list[str]:
    issues = []
    if len(df) != 162:
        issues.append(f"Jumlah baris {len(df)} (diharapkan 162).")
    per_year = df.groupby("tahun").size()
    bad = per_year[per_year != 27]
    if not bad.empty:
        issues.append("Tahun dengan jumlah wilayah ≠ 27: " + ", ".join(f"{t} ({n})" for t, n in bad.items()))
    if df.duplicated(["kode_kabupaten_kota", "tahun"]).any():
        issues.append("Ada baris ganda untuk kombinasi wilayah–tahun yang sama.")
    return issues


@st.cache_data
def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Per tahun: n, korelasi Pearson r, garis tren, rata-rata (dari kolom file), jumlah prioritas utama."""
    out = []
    for t, g in df.groupby("tahun"):
        r = float(np.corrcoef(g["ipm"], g["p2"])[0, 1])
        slope, icpt = np.polyfit(g["ipm"], g["p2"], 1)
        kab, kota = g[g["tipe"] == "Kabupaten"], g[g["tipe"] == "Kota"]
        out.append(
            dict(
                tahun=t, n=len(g), r=r, slope=float(slope), intercept=float(icpt),
                r_kab=float(np.corrcoef(kab["ipm"], kab["p2"])[0, 1]), r_kota=float(np.corrcoef(kota["ipm"], kota["p2"])[0, 1]),
                n_kab=len(kab), n_kota=len(kota),
                avg_ipm=g["ipm_rata2_kabkota"].iloc[0], avg_p2=g["p2_rata2_kabkota"].iloc[0],
                avg_ipm_asli=float(round(g["ipm"].mean(), 8)), avg_p2_asli=float(round(g["p2"].mean(), 8)),  # belum dibulatkan, untuk perbandingan
                avg_ipm_yoy=g["ipm_rata2_kabkota_yoy"].iloc[0], avg_p2_yoy=g["p2_rata2_kabkota_yoy"].iloc[0],
                tertinggal=int((g["status"] == "Prioritas Utama").sum()),
            )
        )
    return pd.DataFrame(out).set_index("tahun")


# Sumber data: file bawaan, atau unggahan bila file tidak ada
if DATA_PATH.exists():
    df = load_data(DATA_PATH)
else:
    up = st.file_uploader("Unggah master_ipm_p2_jabar.csv", type="csv")
    if up is None:
        st.info("File data tidak ditemukan di folder `dataset/`. Unggah CSV untuk melanjutkan.")
        st.stop()
    df = load_data(up)

issues = validate(df)
summ = summarize(df)
YEARS = sorted(df["tahun"].unique().tolist())
REGION_NAMES = (
    df.drop_duplicates("kode_kabupaten_kota")
    .sort_values(["tipe", "nama_label"])["nama_label"].tolist()
)
N_WIL = int(summ["n"].iloc[-1])


# ─────────────────────────────────────────────────────────────────────────────
# Helper format (angka gaya Indonesia: koma desimal)
# ─────────────────────────────────────────────────────────────────────────────
def fx(v, d: int = 2) -> str:
    return "n/a" if v is None or pd.isna(v) else f"{v:.{d}f}".replace(".", ",")


def sg(v, d: int = 2) -> str:
    return "n/a" if v is None or pd.isna(v) else f"{v:+.{d}f}".replace(".", ",")


def tone(v, good_up: bool) -> str:
    if v is None or pd.isna(v) or v == 0:
        return "flat"
    return "good" if (v > 0) == good_up else "bad"


def strength(r: float) -> str:
    a = abs(r)
    return "sangat lemah" if a < 0.2 else "lemah" if a < 0.4 else "sedang" if a < 0.6 else "kuat" if a < 0.8 else "sangat kuat"


def p_korelasi(r: float, n: int) -> float:
    """p-value dua sisi untuk H0: rho = 0, pendekatan Fisher z (tanpa scipy)."""
    return math.erfc(abs(math.atanh(r)) * math.sqrt(n - 3) / math.sqrt(2))


def p_beda_korelasi(r1: float, r2: float, n: int) -> float:
    """p-value dua sisi untuk beda dua korelasi (Fisher z, dianggap independen)."""
    return math.erfc(abs(math.atanh(r2) - math.atanh(r1)) / math.sqrt(2 / (n - 3)) / math.sqrt(2))


def erat(r: float) -> str:
    """Label awam untuk korelasi, mis. 'Kuat, berlawanan arah'."""
    return f"{strength(r).capitalize()}, {'berlawanan arah' if r < 0 else 'searah'}"


def delta_txt(v, good_up: bool):
    """Teks delta untuk st.metric: (teks, warna). Tanda +/- di depan menentukan arah panah."""
    if v is None or pd.isna(v):
        return None, "off"
    if v == 0:
        return "+0,00 (tetap)", "off"
    return f"{sg(v)} ({'membaik' if (v > 0) == good_up else 'memburuk'})", ("normal" if good_up else "inverse")


def banding(v: float, rata: float, di_atas: str, di_bawah: str) -> str:
    """Bandingkan nilai dengan rata-rata asli. Kalau angka 2 desimalnya sama, desimal rata-rata ditambah supaya bedanya terlihat."""
    if v == rata:
        return f"sama dengan rata-rata {fx(rata)}"
    arah = di_atas if v > rata else di_bawah
    if fx(v) != fx(rata):
        return f"{arah} rata-rata {fx(rata)}"
    d = next(k for k in range(3, 9) if round(rata, k) != round(v, k))
    return f"sedikit {arah} rata-rata {fx(rata, d)}"


def base_layout(fig: go.Figure, height: int, **kw) -> go.Figure:
    fig.update_layout(
        height=height, template="plotly_white", font=dict(family=FONT, size=12, color=INK), separators=",.",
        margin=dict(l=8, r=8, t=8, b=8), hoverlabel=dict(bgcolor="white", font_size=12, font_family=FONT, bordercolor=GRID),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", **kw,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID)
    return fig


SEKITAR_JKT_BDG = ["Kab. Bogor", "Kota Bogor", "Kota Depok", "Kab. Bekasi", "Kota Bekasi",
                   "Kota Bandung", "Kota Cimahi", "Kab. Bandung", "Kab. Bandung Barat"]


def artinya(teks: str) -> None:
    """Satu kalimat kesimpulan di bawah visual, ukuran teks isi."""
    st.markdown(f'<div class="body" style="margin:.4rem 0 .2rem"><b>Artinya:</b> {teks}</div>', unsafe_allow_html=True)


def section(judul: str, catatan: str = "") -> None:
    st.markdown(f'<div class="section-h">{judul}</div>' + (f'<div class="note">{catatan}</div>' if catatan else ""),
                unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# State, navigasi & filter
# ─────────────────────────────────────────────────────────────────────────────
st.session_state.setdefault("tahun", DEFAULT_YEAR if DEFAULT_YEAR in YEARS else YEARS[-1])
st.session_state.setdefault("wilayah", ALL_LABEL)
# halaman bisa dibuka langsung lewat alamat, mis. ...?hal=2 (dan alamat ikut berubah saat pindah halaman)
_q = st.query_params.get("hal")
st.session_state.setdefault("halaman", PAGES[int(_q) - 1] if _q in {"1", "2", "3"} else PAGES[0])


def goto(page: str):
    st.session_state["halaman"] = page
    st.query_params["hal"] = str(PAGES.index(page) + 1)
    st.session_state["pindah"] = st.session_state.get("pindah", 0) + 1


def reset_filters():
    st.session_state["tahun"] = DEFAULT_YEAR if DEFAULT_YEAR in YEARS else YEARS[-1]
    st.session_state["wilayah"] = ALL_LABEL


def pick_from_chart(chart_key: str):
    """Klik titik di chart → sorot wilayah (klik wilayah yang sama lagi → batal)."""
    ev = st.session_state.get(chart_key)
    try:
        pts = ev["selection"]["points"]
    except (KeyError, TypeError):
        return
    if not pts:
        return
    cd = pts[0].get("customdata")
    name = cd[0] if isinstance(cd, (list, tuple)) else cd
    if name not in REGION_NAMES:
        name = pts[0].get("y")   # grafik sebelum–sesudah: nama wilayah ada di sumbu y
    if name in REGION_NAMES:
        st.session_state["wilayah"] = ALL_LABEL if st.session_state.get("wilayah") == name else name


PAGE_ICONS = {PAGES[0]: ":material/dashboard:", PAGES[1]: ":material/scatter_plot:", PAGES[2]: ":material/travel_explore:"}

# Sidebar kiri: nama dashboard, navigasi, filter, info sumber (sama di semua halaman)
with st.sidebar:
    st.markdown('<div class="sb-brand">📊 IPM &amp; Kemiskinan<br>Jawa Barat</div>', unsafe_allow_html=True)
    st.markdown('<div class="sb-label">Menu</div>', unsafe_allow_html=True)
    for p in PAGES:
        st.button(p, key=f"nav_{p}", on_click=goto, args=(p,), width="stretch", icon=PAGE_ICONS[p],
                  type="primary" if st.session_state["halaman"] == p else "tertiary")
    st.markdown('<div class="sb-label">Filter data</div>', unsafe_allow_html=True)
    st.selectbox("Tahun", YEARS, key="tahun")
    st.selectbox("Kabupaten/kota", [ALL_LABEL] + REGION_NAMES, key="wilayah",
                 help="Pilih satu wilayah untuk menyorotnya di peta, grafik, dan tabel. Bisa juga dengan mengklik titik di grafik.")
    st.button("↺ Atur ulang filter", on_click=reset_filters, width="stretch")
    st.markdown(f'<div class="sb-info">Sumber: BPS Provinsi Jawa Barat<br>Periode: {YEARS[0]}–{YEARS[-1]}<br>'
                f'Cakupan: {N_WIL} kabupaten/kota</div>', unsafe_allow_html=True)

PAGE = st.session_state["halaman"]
TAHUN = int(st.session_state["tahun"])
WIL = None if st.session_state["wilayah"] == ALL_LABEL else st.session_state["wilayah"]
_yi = YEARS.index(TAHUN)
PREV = YEARS[_yi - 1] if _yi > 0 else None
S = summ.loc[TAHUN]
yr = df[df["tahun"] == TAHUN].copy()
sel = yr[yr["nama_label"] == WIL].iloc[0] if WIL else None
r0 = summ.iloc[0]

for msg in issues:
    st.warning("Cek data: " + msg)


def gulir_ke_atas() -> None:
    """Setelah pindah halaman, tampilan mulai dari atas (butuh Streamlit >= 1.52; di versi lama dilewati)."""
    n = st.session_state.get("pindah", 0)
    if n:
        try:
            st.html(f"<script>/* {n} */ document.querySelector('[data-testid=\"stMain\"]')?.scrollTo(0, 0);</script>",
                    unsafe_allow_javascript=True)
        except TypeError:
            pass


def page_label(nama: str) -> None:
    st.markdown(f'<div class="crumb">{nama} · {TAHUN}' + (f" · {WIL}" if WIL else "") + "</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Komponen grafik (dipakai ulang di beberapa halaman)
# ─────────────────────────────────────────────────────────────────────────────
def map_chart(key: str, height: int = 430):
    mode = st.segmented_control("Warna peta", ["Status", "IPM", "P2"], default="Status", key=f"{key}_mode",
                                label_visibility="collapsed") or "Status"
    fig = go.Figure()
    hover = (
        "<b>%{customdata[0]}</b><br>IPM %{customdata[1]:.2f} (%{customdata[2]})"
        "<br>P2 %{customdata[3]:.2f} (%{customdata[4]})<br>Status: %{customdata[5]}<extra></extra>"
    )
    cd_cols = lambda d: np.stack([d["nama_label"], d["ipm"], d["ipm_yoy"].map(sg), d["p2"], d["p2_yoy"].map(sg), d["status"]], axis=-1)
    if sel is not None:
        fig.add_trace(go.Scattermap(lat=[sel.lat], lon=[sel.lon], mode="markers", marker=dict(size=34, color=INK, opacity=0.85),
                                    hoverinfo="skip", showlegend=False))
    sizes = lambda d: np.where(d["tipe"] == "Kota", 15, 21)
    if mode == "Status":
        for s in STATUSES:
            d = yr[yr["status"] == s]
            if d.empty:
                continue
            fig.add_trace(go.Scattermap(lat=d["lat"], lon=d["lon"], mode="markers", name=f"{s} ({len(d)})",
                                        marker=dict(size=sizes(d), color=STATUS_COLORS[s], opacity=0.9),
                                        customdata=cd_cols(d), hovertemplate=hover))
    else:
        col, scale, title = ("ipm", [[0, "#D8E6EF"], [1, "#174D72"]], "IPM") if mode == "IPM" else ("p2", [[0, "#EEDFEB"], [1, "#653A60"]], "P2 (makin gelap makin parah)")
        fig.add_trace(go.Scattermap(lat=yr["lat"], lon=yr["lon"], mode="markers", name=mode,
                                    marker=dict(size=sizes(yr), color=yr[col], colorscale=scale, opacity=0.92, showscale=True,
                                                colorbar=dict(title=dict(text=title, side="right"), thickness=10, len=0.7)),
                                    customdata=cd_cols(yr), hovertemplate=hover, showlegend=False))
    base_layout(fig, height,
                map=dict(style="carto-positron", center=dict(lat=float(df["lat"].mean()), lon=float(df["lon"].mean())), zoom=7.15),
                showlegend=False)  # arti warna ada di daftar status di sebelah peta
    fig.update_layout(margin=dict(l=8, r=8, t=8, b=8))
    st.plotly_chart(fig, width="stretch", key=key, on_select=lambda: pick_from_chart(key),
                    selection_mode="points", config={"displayModeBar": False, "scrollZoom": True})


def trend_fig(col: str, avg_col: str, yoy_col: str, good_up: bool, accent: str, dec: str) -> go.Figure:
    fig = go.Figure()
    fig.add_vrect(x0=TAHUN - 0.35, x1=TAHUN + 0.35, fillcolor=SEL_C, opacity=0.08, line_width=0, layer="below")
    for name, g in df.sort_values("tahun").groupby("nama_label"):
        if name == WIL:
            continue
        fig.add_trace(go.Scatter(
            x=g["tahun"], y=g[col], mode="lines", name=name, line=dict(color="#CBD5E1", width=1),
            opacity=0.45, showlegend=False,
            customdata=np.stack([g["nama_label"], g[yoy_col].map(sg)], axis=-1),
            hovertemplate="<b>%{customdata[0]}</b><br>%{x}: %{y:" + dec + "} (perubahan %{customdata[1]})<extra></extra>",
        ))
    avg = df.groupby("tahun")[avg_col].first()
    fig.add_trace(go.Scatter(x=avg.index, y=avg.values, mode="lines+markers", name="Rata-rata kab/kota",
                             line=dict(color=INK, width=2 if WIL else 3.5, dash="dash" if WIL else "solid"), marker=dict(size=6 if WIL else 8),
                             hovertemplate="<b>Rata-rata 27 kab/kota</b><br>%{x}: %{y:" + dec + "}<extra></extra>"))
    last = YEARS[-1]
    labels = [(avg.loc[last], f"Rata-rata {fx(avg.loc[last])}", INK)]
    if WIL:
        g = df[df["nama_label"] == WIL].sort_values("tahun")
        fig.add_trace(go.Scatter(
            x=g["tahun"], y=g[col], mode="lines+markers", name=WIL, line=dict(color=accent, width=3.5),
            marker=dict(size=np.where(g["tahun"] == TAHUN, 12, 7), color=accent, line=dict(color="white", width=1.5)),
            customdata=g[yoy_col].map(sg), hovertemplate="<b>" + WIL + "</b><br>%{x}: %{y:" + dec + "} (perubahan %{customdata})<extra></extra>",
        ))
        v = g.loc[g["tahun"] == last, col].iloc[0]
        labels.append((v, f"{WIL} {fx(v)}", accent))
    # label ujung garis, dijaga agar tidak bertumpuk
    span = df[col].max() - df[col].min()
    labels.sort(key=lambda t: t[0])
    if len(labels) == 2 and abs(labels[1][0] - labels[0][0]) < span * 0.06:
        mid = (labels[0][0] + labels[1][0]) / 2
        labels = [(mid - span * 0.035, labels[0][1], labels[0][2]), (mid + span * 0.035, labels[1][1], labels[1][2])]
    for y, t, c in labels:
        fig.add_annotation(x=last, y=y, text=f"<b>{t}</b>", xanchor="left", xshift=10, showarrow=False, font=dict(color=c, size=11))
    base_layout(fig, 320, showlegend=False, hovermode="closest")
    fig.update_layout(margin=dict(l=8, r=185 if WIL else 110, t=8, b=8))  # ruang untuk nama wilayah lengkap
    fig.update_xaxes(tickmode="array", tickvals=YEARS, range=[YEARS[0] - 0.3, YEARS[-1] + 0.3], showgrid=False)
    fig.update_yaxes(tickformat=".0f" if col == "ipm" else dec)
    return fig


def trend_pair(prefix: str):
    t1, t2 = st.columns(2, gap="large")
    with t1:
        st.markdown(f'<b style="color:{IPM_C}">IPM</b> <span class="pill" style="color:{OK_C};background:rgba(38,135,105,.12)">naik = membaik</span>', unsafe_allow_html=True)
        st.plotly_chart(trend_fig("ipm", "ipm_rata2_kabkota", "ipm_yoy", True, IPM_C, ".2f"), width="stretch",
                        key=f"{prefix}_ipm", on_select=lambda: pick_from_chart(f"{prefix}_ipm"), selection_mode="points",
                        config={"displayModeBar": False})
    with t2:
        st.markdown(f'<b style="color:{P2_C}">P2</b> <span class="pill" style="color:{OK_C};background:rgba(38,135,105,.12)">turun = membaik</span>', unsafe_allow_html=True)
        st.plotly_chart(trend_fig("p2", "p2_rata2_kabkota", "p2_yoy", False, P2_C, ".2f"), width="stretch",
                        key=f"{prefix}_p2", on_select=lambda: pick_from_chart(f"{prefix}_p2"), selection_mode="points",
                        config={"displayModeBar": False})


# ─────────────────────────────────────────────────────────────────────────────
# Halaman 1 — Ringkasan: bagaimana perkembangan IPM dan P2 di Jawa Barat?
# ─────────────────────────────────────────────────────────────────────────────
def kpi_card(col_, label, value, delta=None, delta_color="off", caption="", help_=None):
    with col_, st.container(border=True, height="stretch"):
        st.metric(label, value, delta=delta, delta_color=delta_color, help=help_)
        if caption:
            st.caption(caption)


def next_step(teks: str, tombol: str, tujuan: str, key: str) -> None:
    """Penutup halaman: satu kalimat pengantar + tombol ke halaman berikutnya."""
    st.markdown(f'<div class="next">{teks}</div>', unsafe_allow_html=True)
    st.button(tombol, on_click=goto, args=(tujuan,), key=key, type="primary")


def hitung_perubahan() -> tuple[int, int, int]:
    """Jumlah wilayah dengan IPM naik, P2 turun, dan P2 naik dari tahun pertama ke tahun terakhir."""
    awal, akhir = (df[df["tahun"] == t].set_index("nama_label")[["ipm", "p2"]] for t in (YEARS[0], YEARS[-1]))
    d = (akhir - awal).round(2)
    return int((d["ipm"] > 0).sum()), int((d["p2"] < 0).sum()), int((d["p2"] > 0).sum())


def page_ringkasan():
    page_label(PAGES[0])
    a, z = summ.iloc[0], summ.iloc[-1]
    puncak = int(summ["avg_p2"].idxmax())
    naik_ipm, p2_turun, p2_naik = hitung_perubahan()
    p2_akhir = (f"kembali ke level {YEARS[0]}, yaitu sekitar {fx(z.avg_p2)} pada {YEARS[-1]}" if fx(z.avg_p2) == fx(a.avg_p2)
                else f"turun menjadi {fx(z.avg_p2)} pada {YEARS[-1]}")
    st.markdown(
        f"""
<div class="hero">
  <div class="eyebrow">Jawa Barat · {N_WIL} kabupaten/kota · {YEARS[0]}–{YEARS[-1]} · Sumber: BPS Provinsi Jawa Barat</div>
  <h1>Kualitas Hidup Meningkat, Apakah Kemiskinan Makin Ringan?</h1>
  <p><b class="ipm-t">Indeks Pembangunan Manusia (IPM)</b> menggambarkan kualitas hidup masyarakat melalui aspek kesehatan, pendidikan,
  dan standar hidup layak. Sementara itu, <b class="p2-t">Indeks Keparahan Kemiskinan (P2)</b> menunjukkan seberapa berat kondisi
  penduduk miskin. Semakin tinggi IPM, semakin baik kualitas hidup; semakin rendah P2, semakin ringan keparahan kemiskinan.</p>
  <p>Selama {YEARS[0]}–{YEARS[-1]}, rata-rata IPM di {N_WIL} kabupaten/kota Jawa Barat meningkat dari {fx(a.avg_ipm)} menjadi {fx(z.avg_ipm)}.
  Sementara itu, P2 sempat meningkat pada {puncak} sebelum {p2_akhir}.</p>
  <p>Kualitas hidup masyarakat terus meningkat, tetapi apakah perubahan ini dirasakan secara merata di seluruh wilayah?
  <b>Belum.</b> Sejak {YEARS[0]}, IPM naik di {"semua " if naik_ipm == N_WIL else f"{naik_ipm} dari "}{N_WIL} wilayah, tetapi P2 membaik di {p2_turun} wilayah
  dan memburuk di {p2_naik} wilayah.
  Wilayah mana yang menunjukkan kondisi lebih baik, dan mana yang masih perlu mendapat perhatian?</p>
</div>
""",
        unsafe_allow_html=True,
    )

    # 1. Angka kunci
    section(f"Sekilas kondisi {TAHUN}",
            f"Rata-rata {int(S.n)} kabupaten/kota" + (f", dibanding {PREV}." if PREV else " (tahun pertama, belum ada pembanding)."))
    prio = yr[yr["status"] == "Prioritas Utama"].sort_values("p2", ascending=False)
    k1, k2, k3 = st.columns(3)
    kata_ipm = "tetap" if not PREV or S.avg_ipm_yoy == 0 else "meningkat" if S.avg_ipm_yoy > 0 else "menurun"
    kata_p2 = "tidak berubah" if not PREV or S.avg_p2_yoy == 0 else "makin berat" if S.avg_p2_yoy > 0 else "makin ringan"
    dt, dc = delta_txt(S.avg_ipm_yoy, True)
    kpi_card(k1, "Kualitas hidup (IPM)", fx(S.avg_ipm), dt, dc, f"Kualitas hidup {kata_ipm} dibanding {PREV}." if PREV else "Makin tinggi makin baik.",
             "Rata-rata sederhana 27 kab/kota, bukan angka resmi IPM provinsi.")
    dt, dc = delta_txt(S.avg_p2_yoy, False)
    kpi_card(k2, "Keparahan kemiskinan (P2)", fx(S.avg_p2), dt, dc, f"Kemiskinan {kata_p2} dibanding {PREV}." if PREV else "Makin rendah makin baik.",
             "Rata-rata sederhana 27 kab/kota. Makin rendah, makin ringan kondisi penduduk miskin.")
    kpi_card(k3, "Wilayah Prioritas Utama", f"{len(prio)} dari {int(S.n)}", caption="IPM di bawah dan P2 di atas rata-rata.",
             help_="Daftar wilayahnya ada di bagian bawah halaman ini.")

    # Tren sejak tahun pertama
    section(f"Bagaimana perkembangannya sejak {YEARS[0]}?",
            (f"Garis berwarna = {WIL}. Garis hitam putus-putus = rata-rata {int(S.n)} wilayah. Garis abu tipis = wilayah lain."
             if WIL else f"Garis hitam tebal = rata-rata {int(S.n)} wilayah. Garis abu tipis = tiap wilayah.")
            + " Pita abu = tahun yang dipilih. Sumbu IPM tidak dimulai dari 0 supaya perubahannya terlihat.")
    trend_pair("trend_ring")
    ipm_naik_terus = bool((summ["avg_ipm"].diff().dropna() > 0).all())
    p2_a, p2_z, p2_pk = round(a.avg_p2, 2), round(z.avg_p2, 2), round(summ.loc[puncak, "avg_p2"], 2)
    k_ipm = "Rata-rata IPM naik setiap tahun" if ipm_naik_terus else f"Rata-rata IPM naik dari {fx(a.avg_ipm)} menjadi {fx(z.avg_ipm)}"
    if abs(p2_z - p2_a) <= 0.01:
        akhir_p2, jadi_p2 = f"sampai hampir sama dengan {YEARS[0]}", f"kemiskinan belum lebih ringan dibanding {YEARS[0]}"
    elif p2_z < p2_a:
        akhir_p2, jadi_p2 = f"sampai di bawah angka {YEARS[0]}", f"kemiskinan juga lebih ringan dibanding {YEARS[0]}"
    else:
        akhir_p2, jadi_p2 = f"tetapi masih di atas angka {YEARS[0]}", f"kemiskinan justru lebih berat dibanding {YEARS[0]}"
    k_p2 = (f"P2 sempat naik pada {puncak} lalu turun lagi {akhir_p2}" if puncak not in (YEARS[0], YEARS[-1])
            else f"P2 bergerak dari {fx(p2_a)} menjadi {fx(p2_z)}")
    artinya(f"{k_ipm}, sedangkan {k_p2}. Jadi kualitas hidup membaik, tetapi {jadi_p2}." if ipm_naik_terus or z.avg_ipm > a.avg_ipm
            else f"{k_ipm}, sedangkan {k_p2}.")

    # 2. Gambaran 27 kab/kota: komposisi status, kota vs kabupaten
    section(f"Bagaimana kondisi {int(S.n)} kabupaten/kota pada {TAHUN}?",
            f"Setiap wilayah dibandingkan dengan rata-rata {int(S.n)} kabupaten/kota pada tahun yang sama, lalu dikelompokkan ke empat status. "
            "Semua wilayah dihitung sama, tanpa melihat jumlah penduduknya. Unggul artinya lebih baik dari rata-rata, "
            "bukan berarti sudah tanpa masalah.")
    g_l, g_r = st.columns([3, 2], gap="large")
    with g_l:
        fig = go.Figure()
        grup = [("Kota", yr[yr["tipe"] == "Kota"]), ("Kabupaten", yr[yr["tipe"] == "Kabupaten"])]
        for s in STATUSES:
            n = [int((g["status"] == s).sum()) for _, g in grup]
            fig.add_trace(go.Bar(y=[f"{t} ({len(g)})" for t, g in grup], x=n, orientation="h", name=s, marker_color=STATUS_COLORS[s],
                                 text=[v if v else "" for v in n], textposition="inside", insidetextanchor="middle",
                                 textfont=dict(color="white", size=13), hovertemplate="%{y}: %{x} wilayah " + s + "<extra></extra>"))
        base_layout(fig, 220, barmode="stack", showlegend=False)  # arti warna ada di daftar sebelah kanan
        fig.update_layout(margin=dict(l=8, r=8, t=8, b=8), bargap=0.35)
        fig.update_xaxes(title="Jumlah wilayah", dtick=3, showgrid=True)
        fig.update_yaxes(autorange="reversed", tickfont=dict(size=13))
        st.plotly_chart(fig, width="stretch", key="komposisi", config={"displayModeBar": False})
        (_, g_kota), (_, g_kab) = grup
        u_kota, p_kab = int((g_kota["status"] == "Unggul").sum()), int((g_kab["status"] == "Prioritas Utama").sum())
        p_kota = int((g_kota["status"] == "Prioritas Utama").sum())
        artinya(f"{u_kota} dari {len(g_kota)} kota berstatus Unggul, sedangkan {p_kab} dari {len(g_kab)} kabupaten masuk Prioritas Utama."
                + (" Jadi wilayah yang tertinggal lebih banyak di kabupaten." if p_kab / len(g_kab) > p_kota / len(g_kota) else ""))
    with g_r:
        st.markdown("".join(
            f'<div class="body" style="margin:0 0 8px"><span style="color:{STATUS_COLORS[s]};font-weight:700">● {s}</span><br>'
            f'<span style="font-size:.86rem;color:{MUTED}">{STATUS_ARTI[s][:1].upper() + STATUS_ARTI[s][1:]}.</span></div>' for s in STATUSES
        ), unsafe_allow_html=True)

    # 3. Prioritas
    jenis_t = "semuanya kabupaten" if len(prio) and (prio["tipe"] == "Kabupaten").all() else "campuran kabupaten dan kota"
    section("Wilayah mana yang perlu diprioritaskan?",
            f"Wilayah Prioritas Utama pada {TAHUN}, {jenis_t}. Diurutkan dari kemiskinan paling parah.")
    if len(prio):
        st.markdown('<div class="prio-grid">' + "".join(
            f'<div class="prio-item"><b>{r.nama_label}</b><div>IPM {fx(r.ipm)} · P2 {fx(r.p2)}</div></div>' for r in prio.itertuples()
        ) + "</div>", unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="body">Tidak ada wilayah Prioritas Utama pada {TAHUN}.</div>', unsafe_allow_html=True)

    next_step("<b>Apakah IPM dan kemiskinan memang saling berkaitan?</b> Lihat polanya di halaman berikutnya.",
              "Lanjut ke Analisis Hubungan →", PAGES[1], "go_analisis")


# ─────────────────────────────────────────────────────────────────────────────
# Halaman 2 — Analisis Hubungan: bagaimana hubungan IPM–P2 dan perubahannya?
# ─────────────────────────────────────────────────────────────────────────────
def page_analisis():
    page_label(PAGES[1])
    st.markdown('<div class="page-h">Apakah IPM yang lebih tinggi berkaitan dengan kemiskinan yang lebih ringan?</div>'
                f'<div class="intro">Halaman ini melihat pola hubungan IPM dan P2 di {N_WIL} kabupaten/kota, dan bagaimana pola itu berubah '
                f'sejak {YEARS[0]}.</div>',
                unsafe_allow_html=True)

    # 1. Pola hubungan
    section(f"1. Pola hubungan IPM dan P2 pada {TAHUN}",
            "Satu titik = satu wilayah. Makin ke kanan, kualitas hidup makin baik. Makin ke atas, kemiskinan makin parah. "
            "Batas kotak = rata-rata 27 kab/kota, garis titik-titik = arah umum. Klik titik untuk menyorot wilayah.")
    k3 = N_WIL // 3
    urut_ipm = yr.sort_values("ipm")
    st.markdown(f'<div class="note">Pada {TAHUN}, {k3} wilayah dengan IPM terendah punya rata-rata P2 {fx(urut_ipm.head(k3)["p2"].mean())}, '
                f'sedangkan {k3} wilayah dengan IPM tertinggi {fx(urut_ipm.tail(k3)["p2"].mean())}.</div>', unsafe_allow_html=True)
    c_l, c_r = st.columns([2.2, 1], gap="large")
    xr = [df["ipm"].min() - 0.8, df["ipm"].max() + 0.8]
    # ruang kosong di atas dan di bawah data untuk label pojok, supaya tidak menutupi titik
    yrng = [-0.08, df["p2"].max() * 1.1 + 0.08]
    with c_l:
        fig = go.Figure()
        fig.add_shape(type="rect", x0=xr[0], x1=S.avg_ipm, y0=S.avg_p2, y1=yrng[1], fillcolor=BAD_C, opacity=0.07, line_width=0, layer="below")
        fig.add_shape(type="rect", x0=S.avg_ipm, x1=xr[1], y0=yrng[0], y1=S.avg_p2, fillcolor=OK_C, opacity=0.07, line_width=0, layer="below")
        fig.add_vline(x=S.avg_ipm, line=dict(color="#A7AFA9", width=1))
        fig.add_hline(y=S.avg_p2, line=dict(color="#A7AFA9", width=1))
        # label status di keempat pojok: nama (warna status) + keterangan kecil di bawahnya
        for s, x, y, xa, ya, ket in [
            ("Prioritas Utama", xr[0], yrng[1], "left", "top", "IPM rendah, P2 tinggi"),
            ("Waspada kemiskinan", xr[1], yrng[1], "right", "top", "IPM tinggi, P2 tinggi"),
            ("Berkembang", xr[0], yrng[0], "left", "bottom", "IPM rendah, P2 rendah"),
            ("Unggul", xr[1], yrng[0], "right", "bottom", "IPM tinggi, P2 rendah"),
        ]:
            atas = ya == "top"
            fig.add_annotation(x=x, y=y, xanchor=xa, yanchor=ya, yshift=0 if atas else 14, text=f"<b>{s}</b>",
                               showarrow=False, font=dict(color=STATUS_COLORS[s], size=12))
            fig.add_annotation(x=x, y=y, xanchor=xa, yanchor=ya, yshift=-16 if atas else 0, text=ket,
                               showarrow=False, font=dict(color=MUTED, size=10))
        xs = np.array([yr["ipm"].min(), yr["ipm"].max()])
        fig.add_trace(go.Scatter(x=xs, y=S.slope * xs + S.intercept, mode="lines", name="Arah umum",
                                 line=dict(color=INK, width=2, dash="dot"), hoverinfo="skip"))
        for s in STATUSES:
            d = yr[yr["status"] == s]
            if d.empty:
                continue
            fig.add_trace(go.Scatter(
                x=d["ipm"], y=d["p2"], mode="markers", name=s,
                marker=dict(size=np.where(d["nama_label"] == WIL, 18, 12), color=STATUS_COLORS[s], symbol="circle",
                            opacity=np.where((WIL is None) | (d["nama_label"] == WIL), 0.92, 0.3),
                            line=dict(color=np.where(d["nama_label"] == WIL, INK, "white").tolist(), width=np.where(d["nama_label"] == WIL, 2.5, 1.2).tolist())),
                customdata=np.stack([d["nama_label"], d["rank_ipm"], d["rank_p2"]], axis=-1),
                hovertemplate="<b>%{customdata[0]}</b><br>IPM %{x:.2f} · P2 %{y:.2f}<br>Peringkat IPM %{customdata[1]} · Peringkat P2 %{customdata[2]}<extra>" + s + "</extra>",
            ))
        # Penempatan nama wilayah: untuk tiap label dicoba beberapa arah, lalu dipilih arah yang tidak keluar grafik
        # dan paling sedikit menabrak label lain, label pojok, atau titik lain. Ukuran dalam piksel perkiraan
        # area grafik di layar laptop (±530 × 450 px).
        PW, PH = 530, 450
        px = lambda x, y: ((x - xr[0]) / (xr[1] - xr[0]) * PW, (yrng[1] - y) / (yrng[1] - yrng[0]) * PH)
        titik = [px(a, b) for a, b in zip(yr["ipm"], yr["p2"])]
        kotak_pojok = [(0, 0, 140, 36), (PW - 140, 0, PW, 36), (0, PH - 36, 140, PH), (PW - 140, PH - 36, PW, PH)]
        terpasang = []
        arah_coba = [(36, -26), (36, 26), (-36, -26), (-36, 26), (48, -46), (-48, -46), (48, 46), (-48, 46), (40, 0), (-40, 0)]

        def tabrak(a, b):
            return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

        def label_titik(r, tebal: bool):
            x0, y0 = px(r.ipm, r.p2)
            w, h = (7.2 if tebal else 6.3) * len(r.nama_label) + 12, 20
            terbaik = None
            for ax, ay in arah_coba:
                tx, ty = x0 + ax, y0 + ay
                box = (tx if ax > 0 else tx - w, ty - h / 2, (tx + w) if ax > 0 else tx, ty + h / 2)
                biaya = 1000 * (box[0] < 0 or box[2] > PW or box[1] < 0 or box[3] > PH)
                biaya += 100 * sum(tabrak(box, b) for b in terpasang) + 50 * sum(tabrak(box, b) for b in kotak_pojok)
                biaya += 10 * sum(tabrak(box, (qx - 7, qy - 7, qx + 7, qy + 7)) for qx, qy in titik if (qx, qy) != (x0, y0))
                if terbaik is None or biaya < terbaik[0]:
                    terbaik = (biaya, ax, ay, box)
            _, ax, ay, box = terbaik
            terpasang.append(box)
            fig.add_annotation(x=r.ipm, y=r.p2, text=f"<b>{r.nama_label}</b>" if tebal else r.nama_label,
                               showarrow=True, arrowhead=0, arrowwidth=1, arrowcolor=MUTED,
                               ax=ax, ay=ay, xanchor="left" if ax > 0 else "right",
                               bgcolor="rgba(255,255,255,.85)", bordercolor=INK if tebal else GRID, borderwidth=1,
                               font=dict(size=12 if tebal else 11, color=INK))

        if sel is not None:
            label_titik(sel, True)
        else:
            # tanpa wilayah terpilih: P2 tertinggi, IPM terendah, dan IPM tertinggi diberi nama, lalu setiap status
            # yang belum terwakili mendapat satu nama: P2 tertinggi (Prioritas Utama, Waspada kemiskinan)
            # atau IPM terendah/tertinggi (Berkembang/Unggul) di kelompoknya
            sorot = [yr.loc[yr["p2"].idxmax()], yr.loc[yr["ipm"].idxmin()], yr.loc[yr["ipm"].idxmax()]]
            wakil = {"Prioritas Utama": ("p2", "max"), "Waspada kemiskinan": ("p2", "max"),
                     "Berkembang": ("ipm", "min"), "Unggul": ("ipm", "max")}
            for s, (kol, arah) in wakil.items():
                g = yr[yr["status"] == s]
                if not g.empty and s not in {r.status for r in sorot}:
                    sorot.append(g.loc[g[kol].idxmax() if arah == "max" else g[kol].idxmin()])
            sudah = set()
            for r in sorot:
                if r.nama_label not in sudah:
                    sudah.add(r.nama_label)
                    label_titik(r, False)
        base_layout(fig, 520, showlegend=False)
        fig.update_xaxes(title="IPM (makin ke kanan makin baik) →", range=xr)
        fig.update_yaxes(title="P2 (makin ke atas makin parah) ↑", range=yrng, tickformat=".2f",
                         tickvals=np.round(np.arange(0, yrng[1], 0.1), 1))
        st.plotly_chart(fig, width="stretch", key="scatter_chart", on_select=lambda: pick_from_chart("scatter_chart"),
                        selection_mode="points", config={"displayModeBar": False})

    with c_r:
        warna = OK_C if S.r < 0 else BAD_C
        isi = ("Wilayah dengan IPM lebih tinggi cenderung punya kemiskinan yang lebih ringan" if S.r < 0
               else "Wilayah dengan IPM lebih tinggi justru cenderung punya kemiskinan yang lebih berat")
        lebih_lemah = abs(S.r_kab) < abs(S.r) and abs(S.r_kota) < abs(S.r)
        sig = p_korelasi(S.r, int(S.n)) < 0.05
        uji = "Kecil kemungkinan pola ini hanya kebetulan." if sig else "Tetapi pola ini bisa jadi hanya kebetulan."
        k_kab, k_kota = strength(S.r_kab), strength(S.r_kota)
        nk, nt = int(S.n_kab), int(S.n_kota)
        pisah = (f"Kalau dipisah, kaitannya sama-sama {k_kab} di {nk} kabupaten dan {nt} kota." if k_kab == k_kota else
                 f"Kalau dipisah, kaitannya {k_kab} di {nk} kabupaten dan {k_kota} di {nt} kota.")
        if lebih_lemah:
            pisah += " Jadi sebagian pola berasal dari perbedaan kota dan kabupaten."
        kuat = strength(S.r)
        st.markdown(
            f'<div class="k-lab">Kaitan IPM dan kemiskinan · {TAHUN}</div>'
            f'<div style="color:{warna};margin:.1rem 0 .3rem"><span class="big">{kuat[:1].upper() + kuat[1:]}</span><br>'
            f'<span style="font-weight:700;font-size:1.05rem">Arahnya {"berlawanan" if S.r < 0 else "searah"} · skor {fx(S.r)}</span></div>'
            f'<div class="body">{isi}, meski tidak berlaku untuk semua wilayah. {uji}</div>'
            f'<div class="body" style="margin-top:.6rem">{pisah}</div>'
            '<div class="body" style="margin-top:.6rem"><b>Ingat:</b> berkaitan bukan berarti menyebabkan. '
            'IPM naik belum tentu membuat kemiskinan turun.</div>',
            unsafe_allow_html=True)
        with st.expander("Detail statistik", expanded=False):
            st.markdown(
                f"Korelasi Pearson {fx(S.r)}, dihitung dari {int(S.n)} kabupaten/kota. "
                f"Hasil uji: {'signifikan' if sig else 'tidak signifikan'} pada taraf 5%. "
                f"Dihitung terpisah: {fx(S.r_kab)} di {int(S.n_kab)} kabupaten dan {fx(S.r_kota)} di {int(S.n_kota)} kota. "
                "Skor −1 berarti sangat berlawanan, 0 tidak berkaitan, dan +1 searah.")

    # 2. Perubahan dari tahun ke tahun
    section("2. Apakah hubungannya berubah dari tahun ke tahun?",
            "Skor kaitan tiap tahun. Makin turun mendekati −1, makin erat hubungannya. Titik besar gelap = tahun yang sedang dipilih.")
    rb = summ.reset_index()
    t_l, t_r = st.columns([2.2, 1], gap="large")
    with t_l:
        fig = go.Figure(go.Scatter(
            x=rb["tahun"], y=rb["r"], mode="lines+markers+text", text=rb["r"].map(fx), textposition="top center",
            line=dict(color="#94A3B8", width=2.5),
            marker=dict(size=np.where(rb["tahun"] == TAHUN, 14, 9), color=[SEL_C if t == TAHUN else "#94A3B8" for t in rb["tahun"]],
                        line=dict(color="white", width=1.5)),
            textfont=dict(size=11, color=INK), hovertemplate="%{x}: skor %{y:.2f}<extra></extra>",
        ))
        pad = max(0.08, (rb["r"].max() - rb["r"].min()) * 0.35)
        base_layout(fig, 280)
        fig.update_yaxes(range=[rb["r"].min() - pad, min(0.05, rb["r"].max() + pad)], tickformat=".1f", zeroline=True, zerolinecolor=MUTED)
        fig.update_xaxes(tickmode="array", tickvals=YEARS, showgrid=False, range=[YEARS[0] - 0.4, YEARS[-1] + 0.4])
        st.plotly_chart(fig, width="stretch", key="r_chart", config={"displayModeBar": False})
    with t_r:
        terkuat = int(summ["r"].abs().idxmax())
        z = summ.iloc[-1]
        d_ = abs(z.r) - abs(r0.r)
        kata = "lebih erat" if d_ > 0.02 else "lebih longgar" if d_ < -0.02 else "hampir sama"
        beda_sig = p_beda_korelasi(r0.r, z.r, int(S.n)) < 0.05
        baris = [
            (f"Awal ({YEARS[0]})", fx(r0.r), strength(r0.r).capitalize()),
            (f"Akhir ({YEARS[-1]})", fx(z.r), f"{strength(z.r).capitalize()}, {kata} dibanding {YEARS[0]}"),
        ]
        if terkuat != YEARS[-1]:  # kalau sama dengan tahun akhir, kotaknya dobel
            baris.append(("Paling erat", str(terkuat), f"Skor {fx(summ.loc[terkuat, 'r'])}"))
        st.markdown("".join(
            f'<div class="mini"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{t}</div></div>' for k, v, t in baris
        ), unsafe_allow_html=True)
        arah_ubah = {"lebih erat": "makin erat", "lebih longgar": "makin longgar", "hampir sama": "hampir tidak berubah"}[kata]
        catatan_ubah = (f"Kaitannya terlihat {arah_ubah}, dan perubahannya cukup kuat secara statistik (taraf 5%)." if beda_sig else
                        f"Kaitannya terlihat {arah_ubah}, tetapi belum cukup bukti bahwa perubahannya nyata, karena datanya hanya {N_WIL} wilayah.")
        st.markdown(f'<div class="note">{catatan_ubah}</div>', unsafe_allow_html=True)

    next_step("Tadi kita membandingkan satu wilayah dengan wilayah lain di tahun yang sama. Sekarang, apakah tiap wilayah "
              "ikut membaik dari tahun ke tahun? <b>Wilayah mana yang P2-nya membaik dan mana yang memburuk?</b> "
              "Lihat di halaman berikutnya.",
              "Lanjut ke Eksplorasi Wilayah →", PAGES[2], "go_eksplorasi")


def p2_change(t_akhir: int) -> pd.Series:
    """Perubahan P2 tiap wilayah dari tahun pertama ke t_akhir (dibulatkan 2 desimal, sama dengan tampilan)."""
    p0 = df[df["tahun"] == YEARS[0]].set_index("nama_label")["p2"]
    p1 = df[df["tahun"] == t_akhir].set_index("nama_label")["p2"]
    return (p1 - p0).round(2)


# ─────────────────────────────────────────────────────────────────────────────
# Halaman 3 — Eksplorasi Wilayah: mana yang lebih baik, mana yang perlu perhatian?
# ─────────────────────────────────────────────────────────────────────────────
def page_eksplorasi():
    page_label(PAGES[2])
    st.markdown('<div class="page-h">Wilayah mana yang lebih baik, dan mana yang perlu perhatian?</div>'
                f'<div class="intro">Lihat dulu wilayah mana yang membaik dan memburuk sejak {YEARS[0]}, lalu cek lokasinya di peta. '
                'Pilih satu wilayah untuk melihat perkembangannya.</div>',
                unsafe_allow_html=True)

    # 1. P2 membaik vs memburuk
    t_akhir = TAHUN if TAHUN != YEARS[0] else YEARS[-1]
    ch = p2_change(t_akhir)
    i0 = df[df["tahun"] == YEARS[0]].set_index("nama_label")["ipm"]
    naik_ipm = int((df[df["tahun"] == t_akhir].set_index("nama_label")["ipm"] - i0 > 0).sum())
    section(f"1. Wilayah dengan P2 membaik dan memburuk ({YEARS[0]} → {t_akhir})",
            f"Perubahan P2 tiap wilayah sejak {YEARS[0]}, diurutkan dari perubahan terbesar. Pada periode yang sama IPM naik di "
            f"{'semua ' if naik_ipm == N_WIL else f'{naik_ipm} dari '}{N_WIL} wilayah, tetapi P2 tidak ikut turun di semua wilayah.")
    kiri, kanan = st.columns(2, gap="large")
    for kol, judul, warna, data in [
        (kiri, "Kemiskinan makin ringan", OK_C, ch[ch < 0].sort_values()),
        (kanan, "Kemiskinan makin berat", BAD_C, ch[ch > 0].sort_values(ascending=False)),
    ]:
        with kol:
            baris = "".join(
                f'<div class="row{" hl" if n == WIL else ""}"><span>{n}</span><b style="color:{warna}">{sg(v)}</b></div>' for n, v in data.items())
            st.markdown(f'<div class="chg"><div class="h" style="color:{warna}">{judul} · {len(data)} wilayah</div>{baris}</div>',
                        unsafe_allow_html=True)
    if int((ch == 0).sum()):
        st.caption(f"Tidak berubah: {', '.join(ch[ch == 0].index)}.")
    tipe = df.drop_duplicates("nama_label").set_index("nama_label")["tipe"]
    hit = lambda m, t: int(((tipe.reindex(ch.index) == t) & m).sum())
    artinya(f"Yang membaik ada {hit(ch < 0, 'Kota')} kota dan {hit(ch < 0, 'Kabupaten')} kabupaten, "
            f"yang memburuk {hit(ch > 0, 'Kota')} kota dan {hit(ch > 0, 'Kabupaten')} kabupaten."
            + (" Jadi IPM yang naik belum tentu diikuti kemiskinan yang makin ringan." if naik_ipm and int((ch > 0).sum()) else ""))

    # 2. Peta
    section(f"2. Peta kondisi kabupaten/kota pada {TAHUN}",
            "Tiap titik = satu kab/kota (posisi perkiraan pusat wilayah). Warna = status dibanding rata-rata tahun yang sama. "
            "<b>Klik titik di peta untuk melihat perkembangan wilayahnya.</b>")
    m_l, m_r = st.columns([2.2, 1], gap="large")
    with m_l:
        map_chart("map_eksplorasi", 460)
        if (st.session_state.get("map_eksplorasi_mode") or "Status") == "Status":
            unggul = yr[yr["status"] == "Unggul"]
            if len(unggul):
                artinya(f"{int(unggul['nama_label'].isin(SEKITAR_JKT_BDG).sum())} dari {len(unggul)} wilayah Unggul berada di sekitar Jakarta dan Bandung.")
    with m_r:
        st.markdown("".join(
            f'<div class="body" style="margin:0 0 8px"><span style="color:{STATUS_COLORS[s]};font-weight:700">● {s}</span> '
            f'<span style="color:{MUTED}">({int((yr["status"] == s).sum())})</span><br>'
            f'<span style="font-size:.85rem;color:{MUTED}">{STATUS_ARTI[s][:1].upper() + STATUS_ARTI[s][1:]}.</span></div>' for s in STATUSES
        ), unsafe_allow_html=True)
        if sel is not None:
            w = STATUS_COLORS[sel.status]
            st.markdown(f'<div class="picked">Terpilih: <b>{WIL}</b> · <span style="color:{w};font-weight:700">{sel.status}</span><br>'
                        'Perkembangannya ada di bawah peta. Untuk menutup, klik titiknya lagi atau pilih Semua kabupaten/kota di filter.</div>', unsafe_allow_html=True)

    # Detail wilayah terpilih (hanya muncul kalau ada wilayah yang dipilih)
    if sel is not None:
        warna = STATUS_COLORS[sel.status]
        ipm_vs = banding(sel.ipm, S.avg_ipm_asli, "di atas", "di bawah")
        p2_vs = banding(sel.p2, S.avg_p2_asli, "lebih parah dari", "lebih ringan dari")
        section(f"Perkembangan {WIL}")
        st.markdown(
            f'<div class="body">Pada {TAHUN}, IPM {WIL} <b>{fx(sel.ipm)}</b>, {ipm_vs}. P2-nya <b>{fx(sel.p2)}</b>, '
            f'{p2_vs}. Karena itu statusnya '
            f'<span class="pill" style="color:{warna};background:{warna}1F">{sel.status}</span>: {STATUS_ARTI[sel.status]}.</div>',
            unsafe_allow_html=True)
        st.write("")
        k1, k2, k3 = st.columns(3)
        dt, dc = delta_txt(sel.ipm_yoy, True)
        cap = f"Peringkat {int(sel.rank_ipm)} dari {int(S.n)} (1 = tertinggi) · kategori {sel.kategori_ipm}"
        kpi_card(k1, "Kualitas hidup (IPM)", fx(sel.ipm), dt, dc, cap if dt else f"{cap} · belum ada tahun pembanding")
        dt, dc = delta_txt(sel.p2_yoy, False)
        cap = f"Peringkat {int(sel.rank_p2)} dari {int(S.n)} (1 = paling parah)"
        kpi_card(k2, "Keparahan kemiskinan (P2)", fx(sel.p2), dt, dc, cap if dt else f"{cap} · belum ada tahun pembanding")
        kpi_card(k3, "Status wilayah", sel.status, caption="Dibanding rata-rata 27 kab/kota pada tahun yang sama.",
                 help_=f"{STATUS_DESC[sel.status]} kab/kota tahun yang sama.")
        st.markdown(f'<div class="note" style="margin-top:.8rem">Perkembangan sejak {YEARS[0]}: garis berwarna = {WIL}, '
                    'garis hitam putus-putus = rata-rata 27 kab/kota, garis abu samar = wilayah lain. Pita abu = tahun yang dipilih.</div>',
                    unsafe_allow_html=True)
        trend_pair("trend_wil")  # tren semua wilayah tanpa pilihan sudah ada di Ringkasan

    # 3. Tabel perbandingan
    section(f"3. Membandingkan {int(S.n)} kabupaten/kota pada {TAHUN}",
            "Klik judul kolom untuk mengurutkan. Kolom perubahan dibanding tahun sebelumnya. Peringkat P2: 1 = kemiskinan paling parah.")
    f1, f2 = st.columns([2, 1.3], vertical_alignment="center")
    with f1:
        q = st.text_input("Cari", placeholder="Cari kabupaten/kota…", label_visibility="collapsed")
    with f2:
        hanya_prio = st.toggle(f"Hanya Prioritas Utama ({int(S.tertinggal)})", key="hanya_prio",
                               help="Menampilkan wilayah Prioritas Utama saja, diurutkan dari P2 tertinggi.")
    tb = yr[yr["status"] == "Prioritas Utama"].sort_values("p2", ascending=False) if hanya_prio else yr.sort_values("rank_ipm")
    if q:
        tb = tb[tb["nama_label"].str.contains(q, case=False, regex=False)]

    def arrow_txt(v):
        if pd.isna(v):
            return "n/a"
        return f"{'■' if v == 0 else ('▲' if v > 0 else '▼')} {sg(v)}"

    # nilai disimpan sebagai angka supaya urutannya benar; tampilannya diatur lewat .format di bawah
    show = pd.DataFrame({
        "Peringkat IPM": tb["rank_ipm"].astype(int),
        "Wilayah": tb["nama_label"],
        "IPM": tb["ipm"],
        "Perubahan IPM": tb["ipm_yoy"],
        "P2": tb["p2"],
        "Perubahan P2": tb["p2_yoy"],
        "Peringkat P2": tb["rank_p2"].astype(int),
        "Status": tb["status"],
        "Kategori IPM": tb["kategori_ipm"],
    })
    raw_ipm_yoy, raw_p2_yoy = tb["ipm_yoy"].tolist(), tb["p2_yoy"].tolist()

    def color_delta(raw: list, good_up: bool):
        out = []
        for v in raw:
            t = tone(v, good_up)
            out.append(f"color: {OK_C}; font-weight:600" if t == "good" else f"color: {BAD_C}; font-weight:600" if t == "bad" else f"color: {MUTED}")
        return out

    styler = (
        show.style
        .format({"IPM": fx, "P2": fx, "Perubahan IPM": arrow_txt, "Perubahan P2": arrow_txt})
        .apply(lambda s: color_delta(raw_ipm_yoy, True), subset=["Perubahan IPM"])
        .apply(lambda s: color_delta(raw_p2_yoy, False), subset=["Perubahan P2"])
        .map(lambda s: f"color: {STATUS_COLORS.get(s, MUTED)}; font-weight: 600", subset=["Status"])
        .apply(lambda row: ["background-color: rgba(31,90,70,.10)" if row["Wilayah"] == WIL else "" for _ in row], axis=1)
    )
    st.dataframe(styler, hide_index=True, width="stretch", height=35 * (len(show) + 1) + 3,
                 column_config={"Wilayah": st.column_config.TextColumn("Wilayah", width="medium")})
    st.download_button("⬇ Unduh data tahun ini (CSV)",
                       yr.assign(status_wilayah=yr["status"]).drop(columns=["lat", "lon", "nama_pendek", "status"]).to_csv(index=False).encode("utf-8"),
                       file_name=f"ipm_p2_jabar_{TAHUN}.csv", mime="text/csv")

    # Kesimpulan (seluruh periode, tidak bergantung filter)
    a, z, puncak = summ.iloc[0], summ.iloc[-1], int(summ["avg_p2"].idxmax())
    naik_ipm, p2_turun, p2_naik = hitung_perubahan()
    kali = df[df["status"] == "Prioritas Utama"].groupby("nama_label").size()
    selalu = sorted(kali[kali == len(YEARS)].index)
    section("Kesimpulan")
    p2_a, p2_z, p2_pk = round(a.avg_p2, 2), round(z.avg_p2, 2), round(summ.loc[puncak, "avg_p2"], 2)
    if abs(p2_z - p2_a) <= 0.01:
        k_p2 = f"P2 kembali ke sekitar {fx(p2_z)}"
    elif p2_z < p2_a:
        k_p2 = f"P2 turun dari {fx(p2_a)} menjadi {fx(p2_z)}"
    else:
        k_p2 = f"P2 justru naik dari {fx(p2_a)} menjadi {fx(p2_z)}"
    if puncak not in (YEARS[0], YEARS[-1]):
        k_p2 += f" setelah sempat {fx(p2_pk)} pada {puncak}"
    sig_z = p_korelasi(z.r, int(S.n)) < 0.05
    arah_z = ("wilayah dengan IPM lebih tinggi cenderung punya kemiskinan yang lebih ringan" if z.r < 0
              else "wilayah dengan IPM lebih tinggi justru cenderung punya kemiskinan yang lebih berat")
    poin = [
        f"<b>Perkembangan:</b> rata-rata IPM naik dari {fx(a.avg_ipm)} menjadi {fx(z.avg_ipm)} dan naik di "
        f"{'semua ' if naik_ipm == N_WIL else f'{naik_ipm} dari '}{N_WIL} wilayah, tetapi {k_p2}. "
        f"P2 membaik di {p2_turun} wilayah dan memburuk di {p2_naik} wilayah.",
        f"<b>Hubungan:</b> pada {YEARS[-1]}, {arah_z}. Kaitannya {strength(z.r)}"
        + (", tetapi bukan bukti sebab-akibat." if sig_z else " dan polanya bisa jadi hanya kebetulan. Ini juga bukan bukti sebab-akibat."),
    ]
    if selalu:
        nama = ", ".join(selalu[:-1]) + ", dan " + selalu[-1] if len(selalu) > 2 else " dan ".join(selalu)
        poin.append(f"<b>Prioritas:</b> {nama} selalu berstatus Prioritas Utama setiap tahun sejak {YEARS[0]}.")
    st.markdown('<ul class="body" style="max-width:920px;padding-left:1.2rem;margin:0">'
                + "".join(f'<li style="margin-bottom:.35rem">{t}</li>' for t in poin) + "</ul>", unsafe_allow_html=True)

    section("Catatan dan sumber data")
    with st.expander("Definisi, metode, dan keterbatasan", expanded=False):
        st.markdown(
            f"""
<div class="foot">
<b>Sumber data.</b> BPS Provinsi Jawa Barat: Indeks Pembangunan Manusia (IPM) dan Indeks Keparahan Kemiskinan (P2) menurut kabupaten/kota,
diolah menjadi file <i>master_ipm_p2_jabar.csv</i> ({len(df)} baris, {df['kode_kabupaten_kota'].nunique()} wilayah, {YEARS[0]}–{YEARS[-1]}).<br>
<b>IPM</b> mengukur capaian pembangunan manusia dari umur panjang dan hidup sehat, pengetahuan, serta standar hidup layak. Makin tinggi makin baik.<br>
<b>P2</b> menggambarkan ketimpangan pengeluaran di antara penduduk miskin. Makin tinggi nilainya, makin parah kondisi kemiskinan.<br>
<b>Rata-rata 27 kab/kota</b> adalah rata-rata sederhana (tidak dibobot jumlah penduduk), jadi <b>bukan angka resmi</b> IPM/P2 Provinsi Jawa Barat.<br>
<b>Skor kaitan</b> dihitung dengan korelasi Pearson antar 27 kab/kota per tahun; garis arah umum adalah regresi linear sederhana.
Uji signifikansi memakai pendekatan Fisher z (taraf 5%). Pola negatif juga terlihat dengan korelasi Spearman (berbasis peringkat), jadi temuan
tidak hanya bergantung pada Pearson; ini bukan bukti bahwa pencilan tidak berpengaruh sama sekali. Uji beda korelasi antartahun memperlakukan
kedua tahun sebagai sampel terpisah, padahal wilayahnya sama, sehingga hasilnya hanya perkiraan.<br>
<b>Antarwilayah vs dalam wilayah.</b> Korelasi membandingkan wilayah satu dengan lainnya pada tahun yang sama. Ini tidak menunjukkan bahwa
kenaikan IPM di suatu wilayah dari waktu ke waktu pasti diikuti penurunan P2 di wilayah itu.<br>
<b>Warna.</b> Biru = IPM dan ungu = P2 (indikator). Hijau = lebih baik/membaik, merah bata = lebih buruk/memburuk. Kuning tua dan biru keabuan hanya untuk status Waspada kemiskinan dan Berkembang.<br>
<b>Status wilayah</b>: {' · '.join(f'<i>{s}</i> = {STATUS_DESC[s]}' for s in STATUSES)}. Di file data, <i>Berkembang</i> tercatat sebagai
"Kejar IPM" dan <i>Prioritas Utama</i> sebagai "Tertinggal ganda".<br>
<b>Keterbatasan.</b> Korelasi bukan sebab-akibat. Dengan hanya {int(S.n)} wilayah, satu-dua wilayah ekstrem dapat menggeser skor.
Periode {YEARS[0]}–{YEARS[-1]} juga mencakup masa pandemi dan pemulihannya. Titik peta adalah koordinat pusat perkiraan, bukan batas wilayah resmi.
"Sekitar Jakarta dan Bandung" pada kalimat di bawah peta mencakup {", ".join(SEKITAR_JKT_BDG)}.<br>
<span class="m">Peta dasar: © OpenStreetMap contributors © CARTO.</span>
</div>
""",
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Jalankan halaman aktif
# ─────────────────────────────────────────────────────────────────────────────
gulir_ke_atas()
{PAGES[0]: page_ringkasan, PAGES[1]: page_analisis, PAGES[2]: page_eksplorasi}[PAGE]()
