"""Arayüz teması (F5-14): kart, tablo, kenar çubuğu ve renk kuralları tek yerde.

Kaynak: design-system/satici-karar-destek/MASTER.md (ui-ux-pro-max, "Data-Dense Dashboard" stili). Renkler ve aralıklar
oradaki simgelerden alınır; kontrast ≥ 4,5:1, görünür odak, azaltılmış hareket desteği (skill listesi).

Sayfalar stil bilmez: yalnızca `uygula()` (app.py) ve küçük yardımcılar (`rozet`) kullanılır. Streamlit'in yerel
bileşenleri (st.metric, st.title ...) korunur; yalnızca görünümü değişir, böylece erişilebilirlik ve testler bozulmaz.
"""
import streamlit as st

# ====================================================
# 1) SİMGELER (MASTER.md / tokens.css)
# ====================================================

RENK = {
    "birincil": "#1E40AF", "ikincil": "#3B82F6", "vurgu": "#D97706", "zemin": "#F8FAFC", "kart": "#FFFFFF",
    "baslik": "#1E3A8A", "metin": "#1E293B", "soluk": "#475569", "sinir": "#DBEAFE", "sessiz": "#E9EEF6",
    "iyi": "#15803D", "dikkat": "#B45309", "kotu": "#B91C1C",
}
# Rozet tonları: (arka plan, yazı). Yazı/arka plan çiftleri ≥ 4,5:1.
TON = {"iyi": ("#DCFCE7", "#14532D"), "dikkat": ("#FEF3C7", "#78350F"), "kotu": ("#FEE2E2", "#7F1D1D"),
       "bilgi": ("#DBEAFE", "#1E3A8A"), "notr": ("#E9EEF6", "#334155")}

YAZI_TIPI_YEREL = '"Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif'
SAYI_YAZI_TIPI = '"Fira Code", ui-monospace, "Cascadia Mono", Consolas, monospace'
GOOGLE_FONT = ("@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@500;600&family=Fira+Sans:"
               "wght@400;500;600;700&display=swap');")


def rozet(metin, ton="notr"):
    """Küçük durum etiketi (HTML; st.markdown(..., unsafe_allow_html=True) ile). Metin de var, yalnız renk değil."""
    zemin, yazi = TON[ton]
    return (f"<span style='display:inline-block;padding:2px 10px;border-radius:999px;background:{zemin};color:{yazi};"
            f"font-size:0.8rem;font-weight:600;line-height:1.5;white-space:nowrap'>{metin}</span>")


def _css(internet):
    yazi = f'"Fira Sans", {YAZI_TIPI_YEREL}' if internet else YAZI_TIPI_YEREL
    r = RENK
    return f"""
{GOOGLE_FONT if internet else ""}
:root {{
  --renk-birincil: {r['birincil']}; --renk-vurgu: {r['vurgu']}; --renk-zemin: {r['zemin']}; --renk-kart: {r['kart']};
  --renk-baslik: {r['baslik']}; --renk-metin: {r['metin']}; --renk-soluk: {r['soluk']}; --renk-sinir: {r['sinir']};
  --golge-sm: 0 1px 2px rgba(15,23,42,0.06); --golge-md: 0 4px 10px rgba(15,23,42,0.08);
}}
html, body, [class*="st-"], .stApp {{ font-family: {yazi}; }}
/* Simge yazı tipi ezilmesin (aksi halde "dashboard" gibi simge adları metin olarak görünür) */
[data-testid="stIconMaterial"], [data-testid="stExpanderIcon"], .material-symbols-rounded, .material-icons {{
  font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important; }}
.stApp {{ background: var(--renk-zemin); color: var(--renk-metin); }}

/* --- Üst çubuk ve altbilgi: sade */
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stDeployButton"], #MainMenu, footer {{ visibility: hidden; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1280px; }}

/* --- Başlıklar */
h1, [data-testid="stHeading"] h1 {{ color: var(--renk-baslik); font-weight: 700; letter-spacing: -0.01em;
  font-size: 1.85rem; padding-bottom: 0.25rem; }}
h2, h3, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 {{ color: var(--renk-baslik); font-weight: 600;
  letter-spacing: -0.005em; }}
h2 {{ font-size: 1.3rem; }} h3 {{ font-size: 1.1rem; }}
[data-testid="stCaptionContainer"] {{ color: var(--renk-soluk); font-size: 0.9rem; }}
hr {{ border-color: var(--renk-sinir); margin: 1.4rem 0; }}

/* --- Göstergeler: kart */
[data-testid="stMetric"] {{ background: var(--renk-kart); border: 1px solid var(--renk-sinir); border-radius: 12px;
  padding: 14px 16px; box-shadow: var(--golge-sm); transition: box-shadow 180ms ease, border-color 180ms ease; }}
[data-testid="stMetric"]:hover {{ box-shadow: var(--golge-md); border-color: {r['ikincil']}; }}
[data-testid="stMetricLabel"] {{ color: var(--renk-soluk); font-size: 0.82rem; font-weight: 500; }}
[data-testid="stMetricValue"] {{ color: var(--renk-baslik); font-family: {SAYI_YAZI_TIPI}; font-weight: 600;
  font-size: 1.65rem; font-variant-numeric: tabular-nums; }}
[data-testid="stMetricDelta"] {{ font-size: 0.85rem; font-weight: 500; }}

/* --- Çerçeveli kutular (karar kutusu, kartlar) */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {{ border-radius: 12px; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ border-color: var(--renk-sinir) !important; border-radius: 12px;
  background: var(--renk-kart); box-shadow: var(--golge-sm); }}

/* --- Tablolar */
[data-testid="stDataFrame"] {{ border: 1px solid var(--renk-sinir); border-radius: 12px; overflow: hidden;
  box-shadow: var(--golge-sm); }}

/* --- Bilgi kutuları: kenar vurgulu, sakin */
[data-testid="stAlert"] {{ border-radius: 10px; border: 1px solid var(--renk-sinir); border-left-width: 4px; }}

/* --- Açılır kutular */
[data-testid="stExpander"] {{ border: 1px solid var(--renk-sinir); border-radius: 12px; background: var(--renk-kart);
  box-shadow: var(--golge-sm); }}
[data-testid="stExpander"] summary {{ font-weight: 500; }}

/* --- Düğmeler: birincil = vurgu rengi (skill), ikincil = çerçeveli */
.stButton > button, .stDownloadButton > button, [data-testid="stBaseButton-secondary"] {{ border-radius: 8px;
  font-weight: 600; transition: background-color 160ms ease, box-shadow 160ms ease, transform 160ms ease;
  cursor: pointer; min-height: 2.5rem; }}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"],
.stDownloadButton > button[kind="primary"] {{ background: var(--renk-vurgu); border-color: var(--renk-vurgu);
  color: #000000; }}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {{
  background: #B45309; border-color: #B45309; color: #FFFFFF; }}
.stDownloadButton > button, [data-testid="stBaseButton-secondary"] {{ border: 1.5px solid var(--renk-birincil);
  color: var(--renk-birincil); background: var(--renk-kart); }}
.stDownloadButton > button:hover, [data-testid="stBaseButton-secondary"]:hover {{ background: #EFF6FF;
  border-color: var(--renk-birincil); color: var(--renk-birincil); }}

/* --- Sekmeler */
[data-baseweb="tab-list"] {{ gap: 4px; border-bottom: 1px solid var(--renk-sinir); }}
[data-baseweb="tab"] {{ font-weight: 500; padding: 8px 14px; cursor: pointer; }}

/* --- Kenar çubuğu */
[data-testid="stSidebarHeader"] img, [data-testid="stLogo"] {{ height: 2.6rem; }}
[data-testid="stExpander"] summary [data-testid="stIconMaterial"], [data-testid="stExpander"] summary span[class*="material"] {{
  font-family: "Material Symbols Rounded" !important; }}
[data-testid="stSidebar"] {{ background: var(--renk-kart); border-right: 1px solid var(--renk-sinir); }}
[data-testid="stSidebarNavSeparator"] {{ margin: 0.4rem 0; }}
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNavLink"] {{ border-radius: 8px; font-weight: 500;
  transition: background-color 150ms ease; cursor: pointer; }}
[data-testid="stSidebarNavLink"]:hover {{ background: #EFF6FF; }}
[data-testid="stSidebarNavLink"][aria-current="page"] {{ background: #DBEAFE; color: var(--renk-baslik);
  font-weight: 600; }}
[data-testid="stSidebarNav"] span[data-testid="stNavSectionHeader"], [data-testid="stNavSectionHeader"] {{
  color: var(--renk-soluk); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600; }}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ font-size: 0.8rem; }}

/* --- Sohbet */
[data-testid="stChatMessage"] {{
    border-radius: 12px; border: 1px solid var(--renk-sinir); background: var(--renk-kart); }}

/* --- Erişilebilirlik: görünür odak, azaltılmış hareket */
:focus-visible {{ outline: 2px solid var(--renk-birincil); outline-offset: 2px; }}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    transition: none !important; animation: none !important; scroll-behavior: auto !important; }}
}}

/* --- Dar ekran: göstergeler alt alta, boşluk azalır */
@media (max-width: 768px) {{
  .block-container {{ padding-left: 1rem; padding-right: 1rem; padding-top: 1.2rem; }}
  h1 {{ font-size: 1.5rem; }}
  [data-testid="stMetricValue"] {{ font-size: 1.35rem; }}
}}
"""


def uygula(internet=False):
    """Kuralları sayfaya yazar. `internet`: yalnızca internet demosunda Google Fonts'tan Fira Sans/Code yüklenir;
    yerelde (gerçek mağaza verisi) dışarıya yazı tipi isteği gitmez, sistem yazı tipleri kullanılır."""
    st.markdown(f"<style>{_css(internet)}</style>", unsafe_allow_html=True)
