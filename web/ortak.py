"""Web uygulamasının ortak parçaları (F5-01): veri seçimi, önbellekli yükleyiciler, biçim, grafik teması, bileşenler.

Kural: sayfalar sayı hesaplamaz; analiz/, tavsiye/, modeller/ ve ciktilar/ içinden okur. Her sayfa bir karar veya
aksiyonla biter (karar_kutusu).
"""
import json
import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analiz import metrikler as m
from analiz.durum import sayi, tl, yuzde
from hazirlama.ortak import PROJE, VERI, env_degeri
from modeller.ortak.degerlendir import CIKTILAR

__all__ = ["sayi", "tl", "yuzde"]

# Grafik renkleri: doğrulanmış referans palet (dataviz), açık tema adımları. Durum renkleri ayrı ve yalnızca durum için.
SERI = ["#1E40AF", "#D97706", "#0F766E", "#7C3AED", "#BE185D", "#475569", "#0369A1", "#B45309"]
DURUM_RENK = {"iyi": "#15803D", "dikkat": "#B45309", "sorunlu": "#B91C1C"}
DURUM_ETIKET = {"iyi": "İyi", "dikkat": "Dikkat", "sorunlu": "Sorunlu"}
GUVEN_ETIKET = {"yuksek": "Yüksek", "orta": "Orta", "dusuk": "Düşük"}
ETIKET_ADI = {"zarar": "zarar ediyor", "yuksek_iade": "yüksek iade", "iade_artisi": "iade artıyor",
              "kalip_dar": "kalıbı dar", "kalip_bol": "kalıbı bol", "sikayetli": "şikâyetli",
              "satis_dusuyor": "satış düşüyor", "satis_artiyor": "satış artıyor", "olu_stok": "ölü stok",
              "stok_kritik": "stok kritik", "stok_az": "stok az"}
GEREKLI_CIKTILAR = {"F2-04_kalip": "python calistir.py --sadece kalip",
                    "F2-05_stok": "python calistir.py --sadece stok"}


# ====================================================
# 1) VERİ SEÇİMİ
# ====================================================

def veri_setleri():
    return [v for v in ("gercek", "sahte") if (VERI / v / "siparisler.csv").exists()]


def veri_secici():
    """Kenar çubuğunda veri kaynağı. Varsayılan olarak yalnızca demo veri gösterilir (seçim yok);
    gerçek mağaza verisi yalnızca SATICI_GERCEK_VERI=1 ile (proje sahibi, yerelde) seçilebilir."""
    secenekler = veri_setleri()
    if os.environ.get("SATICI_GERCEK_VERI") != "1":
        secenekler = [v for v in secenekler if v != "gercek"] or ["sahte"]
    if st.session_state.get("veri") not in secenekler:
        # Çıktıları üretilmiş ilk veri setiyle başla; hiçbiri yoksa ilkiyle (uyarı kenar çubuğunda görünür)
        st.session_state.veri = next((v for v in secenekler if uretim_bilgisi(v)), secenekler[0])
    adlar = {"gercek": "Gerçek mağaza", "sahte": "Demo mağaza"}
    if len(secenekler) > 1:
        st.sidebar.radio("Veri kaynağı", secenekler, key="veri", format_func=adlar.get)
    else:
        st.sidebar.caption(f"Veri kaynağı: **{adlar[secenekler[0]]}**")
    if st.session_state.veri == "gercek":
        st.sidebar.caption("Gerçek mağaza verisi. Bu ekranı paylaşmayın.")
    u = uretim_bilgisi(st.session_state.veri)
    if u:
        zaman = pd.Timestamp(u["zaman"]).strftime("%d.%m.%Y %H:%M")
        bit = pd.Timestamp(u["veri_araligi"]["bitis"]).strftime("%d.%m.%Y")
        st.sidebar.caption(f"Son güncelleme: {zaman} · veri {bit} tarihine kadar"
                           + ("" if u["basarili"] else " · bazı adımlar hata verdi"))
    else:
        st.sidebar.caption("Çıktılar henüz üretilmedi: `python calistir.py`")
    return st.session_state.veri


def eksik_ciktilar(veri):
    return {ad: komut for ad, komut in GEREKLI_CIKTILAR.items()
            if not (CIKTILAR / veri / "tahminler" / f"{ad}.csv").exists()}


def eksik_uyarisi(veri):
    eksik = eksik_ciktilar(veri)
    if eksik:
        st.warning("Bazı model çıktıları yok; ilgili bölümler boş kalır. Hepsini hazırlamak için: "
                   "`python calistir.py`  \n" + "\n".join(f"- `{k}` → `{v}`" for k, v in eksik.items()))


# ====================================================
# 2) ÖNBELLEKLİ YÜKLEYİCİLER
# ====================================================

def _surum(veri):
    """Önbellek anahtarı: temiz veri (veri/<veri>/*.csv) veya üretilen çıktılar değişince her şey yenilensin.
    Yükleyicilerde parametre adı alt çizgiyle başlamamalı: Streamlit '_' ile başlayan parametreleri anahtara katmaz."""
    dosyalar = list((VERI / veri).glob("*.csv")) + list((CIKTILAR / veri / "tahminler").glob("*.csv"))
    surum = max((p.stat().st_mtime for p in dosyalar), default=0)
    if _SON_SURUM.get(veri) not in (None, surum):
        sureci_tazele()
    _SON_SURUM[veri] = surum
    return surum


_SON_SURUM = {}


def sureci_tazele():
    """Uzun süre açık kalan panel süreci yeni veriyi görsün: modüllerin bellekteki önbellekleri temizlenir."""
    from asistan import araclar, arama
    from modeller.ortak import ozellikler
    m.yenile()
    ozellikler.iade_veri_seti.cache_clear()
    for f in (araclar._model_adlari, araclar._baglanti, araclar._tavsiye_ve_kart, arama.dizin):
        f.cache_clear()


def uretim_bilgisi(veri):
    """calistir.py'nin son çalışması (ciktilar/<veri>/uretim.json) veya None."""
    yol = CIKTILAR / veri / "uretim.json"
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


@st.cache_data(show_spinner="Durum raporu hazırlanıyor…")
def durum_raporu(veri, surum=None):
    from analiz import durum
    return durum.durum_raporu(veri)


@st.cache_data(show_spinner="Tavsiyeler hesaplanıyor…")
def tavsiyeler(veri, surum=None):
    from tavsiye import motor
    liste, hatalar, _ = motor.tavsiyeler(veri)
    return [t.sozluk() for t in liste], hatalar, motor.aksiyon_plani(liste)


@st.cache_data(show_spinner="Ürün kartları hazırlanıyor…")
def kartlar(veri, surum=None):
    from tavsiye import motor, urun_karti
    liste, _, _ = motor.tavsiyeler(veri)
    k, bilgi = urun_karti.kartlar(veri, liste)
    return k, bilgi


@st.cache_data(show_spinner="Uygulanan tavsiyelerin etkisi ölçülüyor…")
def _etki_olcumleri(veri, surum=None, kayitlar_metni=None):
    from tavsiye import etki_takibi
    return etki_takibi.rapor(veri)


def etki_olcumleri(veri):
    """Etki takibi (F3-06): kayıtlar veya veri değişince yeniden ölçülür."""
    from tavsiye import etki_takibi
    kayitlar = etki_takibi.kayitlar(veri)
    if not kayitlar:
        return []
    return _etki_olcumleri(veri, _surum(veri), json.dumps(kayitlar, sort_keys=True, default=str))


@st.cache_data
def dogrulama():
    return json.loads((PROJE / "docs" / "rapor" / "02_dogrulama.json").read_text(encoding="utf-8"))


@st.cache_data
def dogrulama_yorumu():
    metin = (PROJE / "docs" / "rapor" / "02_dogrulama.md").read_text(encoding="utf-8")
    return metin.split("<!-- YORUM -->")[1].split("<!-- /YORUM -->")[0] if "<!-- YORUM -->" in metin else ""


@st.cache_data
def metrik(ad, veri, baslangic=None, bitis=None, kirilim=None):
    return m.hesapla(ad, veri, baslangic, bitis, kirilim=kirilim)


@st.cache_data
def veri_araligi(veri):
    return m.veri_araligi(veri)


@st.cache_data
def cikti(veri, ad, surum=None):
    """ciktilar/<veri>/tahminler/<ad>.csv (yoksa None)."""
    yol = CIKTILAR / veri / "tahminler" / f"{ad}.csv"
    return pd.read_csv(yol, encoding="utf-8-sig") if yol.exists() else None


def tahmin(veri, ad):
    return cikti(veri, ad, _surum(veri))


@st.cache_data
def urun_adlari(veri):
    u = m.tablolar(veri)["urunler"].dropna(subset=["model_kodu"])
    return u.groupby("model_kodu").urun_adi.first().to_dict()


@st.cache_data(show_spinner="Senaryo hesaplanıyor…")
def senaryo(veri, **parametreler):
    from analiz.senaryo import simule
    return simule(veri, **parametreler)


def urun_secimi(etiket, kodlar, adlar, key=None):
    """Ürün seçimi: görünen ad → model kodu (format_func kullanılmaz; testte de aynı çalışır)."""
    secenekler = {(k if adlar.get(k, k) == k else f"{adlar.get(k, k)} ({k})"): k for k in kodlar}
    secim = st.selectbox(etiket, list(secenekler), key=key)
    return secenekler.get(secim)


def yukle(veri):
    """Sayfaların kullandığı üç ana kaynak (önbellekli; çıktılar değişince yenilenir)."""
    s = _surum(veri)
    return durum_raporu(veri, s), tavsiyeler(veri, s), kartlar(veri, s)


# ====================================================
# 3) BİLEŞENLER
# ====================================================

@st.cache_data(show_spinner="Haftalık rapor hazırlanıyor…")
def haftalik_rapor(veri, surum=None):
    from tavsiye.haftalik_rapor import pdf_uret
    return pdf_uret(veri)


def rapor_dugmesi(veri, yer=st):
    """Haftalık PDF raporu indirme düğmesi (önbellekli; çıktılar değişince yeniden üretilir)."""
    bit = veri_araligi(veri)[1]
    yer.download_button("Haftalık raporu indir (PDF)", haftalik_rapor(veri, _surum(veri)), icon=":material/download:",
                        file_name=f"haftalik_rapor_{veri}_{bit:%Y-%m-%d}.pdf", mime="application/pdf")


def tema(fig, yukseklik=320):
    """Grafik teması: şeffaf zemin (açık/koyu temaya uyar), sessiz ızgara, tek eksen, palet sırası."""
    fig.update_layout(height=yukseklik, margin=dict(l=8, r=8, t=32, b=8), colorway=SERI,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(size=13), legend=dict(orientation="h", y=1.08, x=0),
                      hoverlabel=dict(font_size=13), separators=",.")
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.18)", zeroline=False)
    return fig


def cubuk(x, y, baslik="", yatay=False, metin=None, renk=SERI[0], yukseklik=320, hover=None):
    fig = go.Figure(go.Bar(x=y if yatay else x, y=x if yatay else y, orientation="h" if yatay else "v",
                           marker=dict(color=renk, cornerradius=4), text=metin, textposition="outside",
                           hovertemplate=hover))
    fig.update_layout(title=dict(text=baslik, font=dict(size=14)), bargap=0.35)
    fig.update_traces(cliponaxis=False)
    if yatay:
        fig.update_yaxes(autorange="reversed")
        fig.update_layout(margin=dict(r=48))
    return tema(fig, yukseklik).update_layout(margin=dict(l=8, r=48 if yatay else 8, t=32, b=8))


def filtre(sutun, secilenler):
    """Çoklu seçim filtresi: hiçbir şey seçilmediyse hepsi."""
    return sutun.isin(secilenler) if secilenler else pd.Series(True, index=sutun.index)


def durum_rozeti(durum):
    return DURUM_ETIKET.get(durum, durum)


def etiketler_metni(etiketler):
    return ", ".join(ETIKET_ADI.get(e, e) for e in etiketler) or "—"


def karar_kutusu(baslik, maddeler):
    """Her sayfanın sonundaki karar/aksiyon özeti."""
    with st.container(border=True):
        st.markdown(f"**:material/flag: {baslik}**")
        for madde in maddeler:
            st.markdown(f"- {madde}")


def siparis_listesi(t):
    """Talep ve Stok (F5-13): önerilen siparişi olan ürünler, tedarikçiye gönderilecek biçimde (önce tükenecek olan)."""
    s = t[t.siparis > 0].sort_values("stok_hafta")
    return pd.DataFrame({"ürün": s["ürün"], "model kodu": s.model_kodu, "kategori": s.kategori,
                         "stok": s.stok, "haftalık satış hızı": s.haftalik_hiz.round(1),
                         "stok kaç hafta yeter": s.stok_hafta.round(1), "tahmini tükenme": s.tukenme_tarihi,
                         "önerilen sipariş": s.siparis.astype(int)})


def tavsiye_satiri(t):
    etki = tl(t["etki_tl"]) + "/ay" if t["etki_tl"] is not None else "ölçülmedi"
    return {"öncelik": t.get("sira"), "tavsiye": t["baslik"], "aksiyon": t["aksiyon"], "aylık etki": etki,
            "güven": GUVEN_ETIKET.get(t["guven"], t["guven"]), "alan": t["alan"]}


def donem_metni(donem):
    bas, bit = (pd.Timestamp(donem[k]).strftime("%d.%m.%Y") for k in ("baslangic", "bitis"))
    return f"{bas} – {bit}"


# ====================================================
# CLAUDE API ANAHTARI (asistan ve cevap önerici)
# ====================================================

def api_anahtari():
    """Önce bu oturumda girilen anahtar, yoksa ortam değişkeni / .env. Anahtar hiçbir yere yazılmaz."""
    return st.session_state.get("api_anahtari") or env_degeri("ANTHROPIC_API_KEY")


def api_anahtari_kaynagi():
    return "oturum" if st.session_state.get("api_anahtari") else ("env" if env_degeri("ANTHROPIC_API_KEY") else None)


def api_anahtari_dogrula(anahtar):
    """Anahtarı ücretsiz bir çağrıyla (model listesi) dener; (tamam, mesaj) döner."""
    anahtar = anahtar.strip()
    if not anahtar.startswith("sk-ant-"):
        return False, "Anahtar 'sk-ant-' ile başlamalıdır."
    try:
        import anthropic
        anthropic.Anthropic(api_key=anahtar, max_retries=0, timeout=15).models.list(limit=1)
    except Exception as e:                                          # noqa: BLE001 — kullanıcıya göster
        ad = type(e).__name__
        if ad == "AuthenticationError":
            return False, "Anahtar geçersiz veya iptal edilmiş."
        if ad == "PermissionDeniedError":
            return False, "Bu anahtarın erişim izni yok."
        return False, f"Anahtar doğrulanamadı ({ad}); internet bağlantınızı kontrol edin."
    return True, "Bağlandı."


def api_anahtari_formu():
    """Asistan sayfası için anahtar giriş alanı. Anahtar yalnızca bu tarayıcı oturumunun belleğinde tutulur."""
    kaynak = api_anahtari_kaynagi()
    if kaynak:
        a, b = st.columns([3, 1], vertical_alignment="center")
        son = api_anahtari()[-4:]
        a.caption(f":material/key: Claude API anahtarı bağlı (…{son}) · "
                  + ("bu oturumda girildi" if kaynak == "oturum" else ".env dosyasından okundu"))
        if kaynak == "oturum" and b.button("Anahtarı kaldır", key="anahtar_kaldir"):
            del st.session_state["api_anahtari"]
            st.rerun()
        return True
    with st.container(border=True):
        st.markdown("**:material/key: Claude API anahtarınızı girin**")
        st.caption("Asistan, kendi Anthropic hesabınızın API anahtarıyla çalışır; her soru hesabınızdan "
                   "ücretlendirilir (Haiku ≈ 0,08 sent/soru). Anahtar yalnızca bu tarayıcı oturumunun belleğinde "
                   "tutulur: diske, .env dosyasına veya günlüğe yazılmaz; sekmeyi kapatınca silinir. Anahtarı "
                   "[Anthropic Console](https://console.anthropic.com/settings/keys) sayfasından oluşturabilirsiniz.")
        with st.form("anahtar_formu", clear_on_submit=True, border=False):
            deger = st.text_input("API anahtarı", type="password", placeholder="sk-ant-…",
                                  autocomplete="off")
            gonder = st.form_submit_button("Bağlan", type="primary", icon=":material/link:")
        if gonder:
            tamam, mesaj = api_anahtari_dogrula(deger)
            if tamam:
                st.session_state["api_anahtari"] = deger.strip()
                st.rerun()
            st.error(mesaj)
    return False
