"""Satıcı paneli (F5): Streamlit çok sayfalı uygulama.

    streamlit run web/app.py

Panel çıktıları yoksa önce: python calistir.py (günlük: python guncelle.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))       # proje kökü: analiz/, tavsiye/ ... içe aktarılsın

import streamlit as st  # noqa: E402

from web import demo, ortak, stil  # noqa: E402

VARLIKLAR = Path(__file__).resolve().parent / "varliklar"
st.set_page_config(page_title="Satıcı Karar Destek", page_icon=":material/query_stats:", layout="wide")
stil.uygula(internet=demo.internet_demosu())          # tasarım sistemi: web/stil.py
st.logo(str(VARLIKLAR / "logo.svg"), icon_image=str(VARLIKLAR / "ikon.svg"), size="large")
demo.baslat()                       # gerçek veri yoksa (internet demosu): sahte çıktıları hazırlar

SAYFALAR = {
    "Mağaza": [st.Page("sayfalar/genel_bakis.py", title="Genel Bakış", icon=":material/dashboard:", default=True),
               st.Page("sayfalar/aksiyon_plani.py", title="Aksiyon Planı", icon=":material/checklist:"),
               st.Page("sayfalar/urunler.py", title="Ürünler", icon=":material/inventory_2:")],
    "Analiz ve araçlar": [st.Page("sayfalar/iade_beden.py", title="İade ve Beden", icon=":material/straighten:"),
                          st.Page("sayfalar/talep_stok.py", title="Talep ve Stok", icon=":material/warehouse:"),
                          st.Page("sayfalar/finans_senaryo.py", title="Finans ve Senaryo", icon=":material/payments:"),
                          st.Page("sayfalar/musteri_sesi.py", title="Müşteri Sesi", icon=":material/forum:")],
    "Asistan": [st.Page("sayfalar/asistan.py", title="Asistan", icon=":material/smart_toy:")],
    "Şeffaflık": [st.Page("sayfalar/model_dogrulama.py", title="Model Doğrulama", icon=":material/verified:")],
}

ortak.veri_secici()
st.sidebar.divider()
st.sidebar.caption("Sistem yalnızca okur ve önerir; Trendyol'a hiçbir şey yazmaz.")
st.navigation(SAYFALAR).run()
