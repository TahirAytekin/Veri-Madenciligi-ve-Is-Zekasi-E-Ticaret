"""Müşteri Sesi (F5-08): yorum puanları, düşük puanlı ürünler ve müşteri sorusu cevap önerici.

Yorum bölümü yalnızca puanlardan hesaplanır (model kullanılmaz). Yorum metninden şikâyet çıkarımı (F2-06) gerçek testte
başarısız olduğu için arayüzde yer almaz. Cevap önericinin beden önerisi gerçekte doğrulandı (F3-04).
"""
import streamlit as st

from analiz import metrikler as m
from web import demo, ortak
from web.ortak import sayi, yuzde

veri = st.session_state.veri
adlar = ortak.urun_adlari(veri)
MIN_YORUM = 3

st.title("Müşteri Sesi")
st.caption("Ürün yorumlarının puanları ve müşteri sorularına cevap önerisi. Yorum metni analizi bu sürümde yok; "
           "puanlar olduğu gibi gösterilir.")
ortak.eksik_uyarisi(veri)

t = m.tablolar(veri)
y = t["urun_yorumlari"]
if y.empty:
    st.info("Bu veri setinde ürün yorumu yok.")
else:
    k = st.columns(4)
    k[0].metric("Yorum", sayi(len(y)))
    k[1].metric("Ortalama puan", f"{y.puan.mean():.2f}".replace(".", ","))
    k[2].metric("1–2 puanlı yorum", yuzde((y.puan <= 2).mean(), 0))
    k[3].metric("5 puanlı yorum", yuzde((y.puan == 5).mean(), 0))

    p = y.puan.value_counts().sort_index()
    sol, sag = st.columns(2)
    with sol:
        st.plotly_chart(ortak.cubuk([f"{int(i)} puan" for i in p.index], p.values, "Puan dağılımı", metin=p.values,
                                    hover="%{x}: %{y} yorum<extra></extra>"), width="stretch")
    with sag:
        urun = t["urunler"].dropna(subset=["icerik_id", "model_kodu"]).drop_duplicates("icerik_id")
        u = (y.merge(urun[["icerik_id", "model_kodu"]], on="icerik_id").groupby("model_kodu")
             .agg(yorum=("puan", "size"), ortalama_puan=("puan", "mean"), dusuk=("puan", lambda s: (s <= 2).mean())))
        u = u[u.yorum >= MIN_YORUM].sort_values(["ortalama_puan", "yorum"], ascending=[True, False]).head(10)
        st.markdown("**Düşük puanlı ürünler**")
        if u.empty:
            st.caption(f"En az {MIN_YORUM} yorumu olan ürün yok.")
        else:
            st.dataframe(u.assign(ürün=u.index.map(adlar), dusuk=u.dusuk * 100)
                         [["ürün", "yorum", "ortalama_puan", "dusuk"]], hide_index=True, width="stretch",
                         column_config={"ürün": st.column_config.TextColumn(width="medium"),
                                        "yorum": st.column_config.NumberColumn(width="small"),
                                        "ortalama_puan": st.column_config.NumberColumn("puan", format="%.1f"),
                                        "dusuk": st.column_config.ProgressColumn(
                                            "1–2 puanlı yorum", format="%.0f%%", min_value=0, max_value=100)})
            st.caption(f"En az {MIN_YORUM} yorumu olan ürünler, ortalama puanı en düşük olandan başlayarak.")

# --- Cevap önerici
st.divider()
st.subheader("Müşteri sorusu cevap önerici")
st.caption("Beden, kalıp ve stok bilgisi kodla hesaplanır (F3-04: önerilen beden gerçek satıcı cevaplarıyla %45–50 "
           "tam, %94–96 ±1 beden aynı); Claude yalnızca metni mağazanın üslubunda yazar. Yanlış bedenli taslak "
           "otomatik olarak şablona döner. Taslağı göndermeden önce okuyun.")
anahtar = bool(ortak.api_anahtari()) and not demo.internet_demosu()
sorular = t["sorular"].dropna(subset=["model_kodu"]).sort_values("soru_tarihi", ascending=False)


def ornegi_al():
    """Yalnızca seçim değişince soruyu ve ürünü doldurur; kullanıcının sonradan yaptığı düzenleme korunur."""
    o = st.session_state.ornek_soru
    if o != "(kendim yazacağım)":
        st.session_state.cevap_soru = o
        st.session_state.cevap_urun = sorular[sorular.soru == o].model_kodu.iloc[0]


st.selectbox("Son sorulardan seç (isteğe bağlı)", ["(kendim yazacağım)"] + sorular.soru.head(30).tolist(),
             key="ornek_soru", on_change=ornegi_al)
soru = st.text_area("Müşteri sorusu", key="cevap_soru", placeholder="ör. 165 boy 58 kilo hangi bedeni almalıyım?")
kodlar = sorted(adlar)
varsayilan = st.session_state.get("cevap_urun")
if varsayilan in kodlar:
    kodlar.remove(varsayilan)
    kodlar.insert(0, varsayilan)
kod = ortak.urun_secimi("Ürün", kodlar, adlar, key=f"cevap_urun_sec_{varsayilan}")
llm = st.toggle("Claude ile yaz (Haiku 5.5, ≈ 0,02 sent)", value=anahtar, disabled=not anahtar,
                help=None if anahtar else "Claude API anahtarı yok (Asistan sayfasından girilir); şablon kullanılır.")
if veri == "gercek" and llm:
    st.caption("Soru metni, ürün bilgisi ve mağazanın 3 örnek cevabı Anthropic API'ye gönderilir (müşteri kimliği "
               "gönderilmez).")
if st.button("Taslak oluştur", type="primary", disabled=not soru.strip(), icon=":material/edit_note:"):
    from tavsiye.cevap_oner import cevap_oner
    with st.spinner("Taslak hazırlanıyor…"):
        import anthropic
        istemci = anthropic.Anthropic(api_key=ortak.api_anahtari()) if llm else None
        r = cevap_oner(soru, kod, veri, llm=llm, istemci=istemci)
    b = r["bilgiler"]
    with st.container(border=True):
        st.markdown("**Taslak cevap**")
        st.code(r["cevap"], language=None, wrap_lines=True)
        kaynak = {"llm": "Claude", "sablon": "şablon", "sablon_llm_reddedildi": "şablon (LLM taslağı güvenlik "
                  "kontrolünden geçmedi)"}.get(r["kaynak"], r["kaynak"])
        st.caption(f"Kaynak: {kaynak}" + (f" · maliyet ${r['maliyet_usd']:.4f}" if r["maliyet_usd"] else "")
                   + (" · Bilgiler soruyu tam cevaplamaya yetmeyebilir; göndermeden önce tamamlayın."
                      if r["emin_degil"] else ""))
    with st.expander("Kodla hesaplanan bilgiler"):
        st.markdown(f"- Konu: **{b['konu']}** · boy: {b['boy'] or '—'} · kilo: {b['kilo'] or '—'}\n"
                    f"- Önerilen beden: **{b['setteki_en_yakin'] or '—'}**"
                    + (f" (stokta {'var' if b['onerilen_stokta'] else 'yok'})" if b["setteki_en_yakin"] else "")
                    + f"\n- Kalıp: {b['kalip']['etiket']} ({b['kalip']['beden_iadesi']} beden iadesi)"
                    + (f"\n- Eksik: {', '.join(b['eksik'])}" if b["eksik"] else ""))

ortak.karar_kutusu("Karar", [
    "Düşük puanlı ürünlerin yorumlarını Trendyol panelinden okuyup beden tablosu, kumaş ya da fotoğraf düzeltmesine "
    "karar verin.",
    "Beden sorularını cevap önericiyle hızlı cevaplayın; cevap süresi müşteri hizmeti puanını etkiler.",
])
