"""Aksiyon Planı (F5-03): haftalık plan, tüm tavsiyeler (filtreli), beklenen kazanç, "yapıldı" işareti, indirme."""
import json

import pandas as pd
import streamlit as st

from modeller.ortak.degerlendir import CIKTILAR
from tavsiye import etki_takibi
from web import ortak
from web.ortak import tl

veri = st.session_state.veri
_, (tavsiyeler, hatalar, plan), _ = ortak.yukle(veri)
YAPILANLAR = CIKTILAR / veri / "yapilanlar.json"


def yapilanlar():
    try:
        return set(json.loads(YAPILANLAR.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return set()


def isaretle(tid):
    s = yapilanlar()
    s.symmetric_difference_update({tid})
    YAPILANLAR.parent.mkdir(parents=True, exist_ok=True)
    YAPILANLAR.write_text(json.dumps(sorted(s), ensure_ascii=False), encoding="utf-8")
    if tid in s:                                    # etki takibi (F3-06): uygulama tarihi = verinin son günü
        etki_takibi.kaydet(veri, next(x for x in plan["aksiyonlar"] if x["id"] == tid))
    else:
        etki_takibi.sil(veri, tid)


st.title("Aksiyon Planı")
st.caption("Öncelik = beklenen aylık katkı payı × güven. Etkiler ürün maliyeti hariç ve kısmen örtüşür; toplamı üst "
           "sınırdır. Kurallar: docs/TAVSIYE_KURALLARI.md")
ortak.eksik_uyarisi(veri)
ortak.rapor_dugmesi(veri)
if hatalar:
    st.warning("Bazı kurallar çalışmadı: " + ", ".join(hatalar))

yapildi = yapilanlar()
a = plan["aksiyonlar"]
k1, k2, k3, k4 = st.columns(4)
k1.metric("Tavsiye", len(tavsiyeler))
k2.metric("Bu haftanın planı", len(a))
k3.metric("Planın aylık etkisi (üst sınır)", tl(plan["toplam_aylik_etki_tl"]))
k4.metric("Yapıldı", f"{sum(x['id'] in yapildi for x in a)} / {len(a)}")

# --- Haftalık plan
st.subheader("Bu haftanın planı")
def plan_karti(x):
    with st.container(border=True):
        sol, sag = st.columns([0.04, 0.96])
        sol.checkbox("yapıldı", value=x["id"] in yapildi, key=f"yap_{x['id']}", label_visibility="collapsed",
                     on_change=isaretle, args=(x["id"],))
        etki = f"**{tl(x['etki_tl'])}/ay**" if x["etki_tl"] is not None else "etki ölçülmedi"
        ustu = "~~" if x["id"] in yapildi else ""
        sag.markdown(f"{ustu}**{x['sira']}. {x['baslik']}**{ustu} · {etki} · güven "
                     f"{ortak.GUVEN_ETIKET[x['guven']]}  \n↳ {x['aksiyon']}")
        with sag.expander("Kanıt ve hesap"):
            st.write(x["aciklama"])
            if x["etki_aciklama"]:
                st.caption(f"Etki: {x['etki_aciklama']}")
            st.caption(f"Güven: {x['guven_gerekcesi']}")
            if x["varsayimlar"]:
                st.caption("Varsayımlar: " + ", ".join(f"{k} = {v}" for k, v in x["varsayimlar"].items()))
            kaynak = x["kanit"].get("kaynak", [])
            if kaynak:
                st.caption("Kaynak: " + ", ".join(kaynak))


for x in a[:3]:
    plan_karti(x)
if len(a) > 3:
    with st.expander(f"Planın devamı: {len(a) - 3} aksiyon daha"):
        for x in a[3:]:
            plan_karti(x)

# --- Tüm tavsiyeler
st.divider()
st.subheader("Tüm tavsiyeler")
t = pd.DataFrame(tavsiyeler)
sol, orta, sag = st.columns(3)
alanlar = sol.multiselect("Alan", sorted(t.alan.unique()), placeholder="Hepsi")
guvenler = orta.multiselect("Güven", ["yuksek", "orta", "dusuk"], format_func=ortak.GUVEN_ETIKET.get,
                           placeholder="Hepsi")
yalniz_olculen = sag.toggle("Yalnızca etkisi ölçülenler")
s = t[ortak.filtre(t.alan, alanlar) & ortak.filtre(t.guven, guvenler)]
if yalniz_olculen:
    s = s[s.etki_tl.notna()]
etki = [tl(v) if pd.notna(v) else "ölçülmedi" for v in s.etki_tl]
tablo = pd.DataFrame({"tavsiye": s.baslik, "aksiyon": s.aksiyon, "aylık etki": etki,
                      "güven": s.guven.map(ortak.GUVEN_ETIKET), "önem": s.onem.str.capitalize(),
                      "alan": s.alan, "yapıldı": s.id.isin(yapildi)})
st.dataframe(tablo, hide_index=True, width="stretch",
             column_config={"tavsiye": st.column_config.TextColumn(width="large"),
                            "aksiyon": st.column_config.TextColumn(width="medium"),
                            "aylık etki": st.column_config.TextColumn(width="small")})
st.caption(f"{len(s)} tavsiye gösteriliyor.")

# --- Etki takibi (F3-06)
st.divider()
st.subheader("Uygulanan tavsiyelerin etkisi")
st.caption("'Yapıldı' işaretlediğiniz tavsiyenin izlediği metrik, uygulamadan önceki ve sonraki dönemde "
           "karşılaştırılır; ürün tavsiyelerinde mağazanın geri kalanındaki değişim düşülür (mevsim, kampanya). "
           "Gürültü bandı: hiçbir şey yapılmamış rastgele ürün ve tarihlerde farkların %90'ı. Nedensellik kanıtı "
           "değildir; yön ve büyüklük göstergesidir. Yöntem: docs/TAVSIYE_KURALLARI.md → Etki takibi")
olcumler = ortak.etki_olcumleri(veri)
if not olcumler:
    st.info("Henüz 'yapıldı' işaretlenen tavsiye yok. İşaretlediğinizde uygulama tarihi kaydedilir; 4 hafta sonra "
            "(iade oranında 6 hafta + 21 gün iade süresi) etkisi burada ölçülür.")
else:
    DURUM = {"olumlu": "Olumlu", "olumsuz": "Olumsuz", "belirsiz": "Gürültü içinde", "bekliyor": "Bekliyor",
             "yetersiz_veri": "Yetersiz veri"}

    def _fark(s, alan):
        x = s[alan]
        if x is None:
            return "—"
        if s["goreli"]:
            return f"{x * 100:+.1f}%".replace(".", ",")
        return (f"{x * 100:+.1f} puan" if s["birim"] == "oran" else f"{x:+.2f}").replace(".", ",")

    e = pd.DataFrame([{
        "tavsiye": s["baslik"], "uygulama": s["uygulama_tarihi"], "sonuç": DURUM[s["durum"]],
        "izlenen": s["metrik_baslik"], "fark": _fark(s, "fark"),
        "gürültü bandı": "—" if s["band_alt"] is None else f"{_fark(s, 'band_alt')} … {_fark(s, 'band_ust')}",
        "kontrol": s["kontrol"], "beklenen (TL/ay)": s["beklenen_tl"], "gerçekleşen (TL/ay)": s["gerceklesen_tl"],
        "ölçülebilir": s["olculebilir_tarih"] if s["durum"] == "bekliyor" else "",
    } for s in olcumler])
    d = e["sonuç"].value_counts()
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Uygulanan", len(e))
    k2.metric("Olumlu", int(d.get(DURUM["olumlu"], 0)))
    k3.metric("Olumsuz", int(d.get(DURUM["olumsuz"], 0)))
    k4.metric("Bekleyen", int(d.get(DURUM["bekliyor"], 0)))
    st.dataframe(e, hide_index=True, width="stretch",
                 column_config={"tavsiye": st.column_config.TextColumn(width="large"),
                                "beklenen (TL/ay)": st.column_config.NumberColumn(format="%,.0f"),
                                "gerçekleşen (TL/ay)": st.column_config.NumberColumn(
                                    format="%,.0f", help="katkı payının aylık değişimi; kontrol yoksa mevsim etkisi "
                                                         "de içindedir")})

# --- İndir
plan_metni = "\n".join([f"# Haftalık aksiyon planı ({veri})", ""] + [
    f"{x['sira']}. [{'x' if x['id'] in yapildi else ' '}] {x['baslik']} — "
    f"{tl(x['etki_tl']) + '/ay' if x['etki_tl'] is not None else 'etki ölçülmedi'}\n   {x['aksiyon']}" for x in a])
sol, sag = st.columns(2)
sol.download_button("Planı indir (.md)", plan_metni, file_name=f"aksiyon_plani_{veri}.md", mime="text/markdown")
sag.download_button("Tüm tavsiyeleri indir (.csv)", tablo.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"tavsiyeler_{veri}.csv", mime="text/csv")

ortak.karar_kutusu("Karar", [
    "Planı yukarıdan aşağıya uygulayın; tamamlananları işaretleyin (bu bilgisayarda saklanır).",
    "Etkisi ölçülmeyen tavsiyeler (şikâyet, sezon, çapraz satış) TL ile sıralanamaz; plana ayrı yer verilir.",
    "Bir tavsiyenin nedenini sormak için Asistan'ı kullanın: \"…tavsiyesini neden verdin?\"",
])
