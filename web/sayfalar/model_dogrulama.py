"""Model Doğrulama (F5-10): gerçek veride doğrulanan modeller ve geri kalan testlerin kısa özeti.

Kaynak: docs/rapor/02_dogrulama.json (python -m modeller.dogrulama_raporu). Modeller sahteyle eğitilip gerçekle test
edildi; arayüzde yalnızca gerçek testte referansı anlamlı geçen modeller kullanılır. Geçemeyenler tek bir kapalı kutuda,
sonuçlarıyla birlikte listelenir: neyin test edilip neyin kullanılmadığı gizlenmez.
"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from web import ortak

d = ortak.dogrulama()
satirlar = d["satirlar"]
basarili = [s for s in satirlar if s["karar"] == "basarili"]
diger = [s for s in satirlar if s["karar"] != "basarili"]


def _sayi(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")


def _fark(s):
    return f"{s['fark']:+.3f} [{s['alt']:+.3f}, {s['ust']:+.3f}]".replace(".", ",")


st.title("Model Doğrulama")
st.caption(f"Modeller yalnızca sahte veriyle eğitildi; gerçek veri yalnızca test için kullanıldı (test dönemi "
           f"{ortak.donem_metni(d['test_donemi'])}). Tasarım ve başarı ölçütü her modelde eğitimden önce yazıldı.")

k1, k2, k3 = st.columns(3)
k1.metric("Test edilen model", len(satirlar))
k2.metric("Gerçekte doğrulanan", len(basarili), help="Referansı anlamlı geçen modeller; arayüzde bunlar kullanılır.")
k3.metric("Arayüzde kullanılmayan", len(diger))
st.info("**Doğrulama ölçütü:** model, eğitim gerektirmeyen en güçlü basit yöntemi (referans) gerçek veride geçmeli ve "
        "farkın %95 güven aralığı 0'ın doğru tarafında olmalı. Bu ölçütü sağlamayan model arayüze alınmaz.")

# --- Doğrulanan modeller
st.subheader("Doğrulanan modeller")
if not basarili:
    st.info("Gerçek testte doğrulanan model yok.")
for sutun, s in zip(st.columns(max(len(basarili), 1)), basarili):
    with sutun, st.container(border=True):
        st.markdown(f"**{s['ad']}** · {s['id']}")
        st.markdown(f"{s['soru']}")
        a, b = st.columns(2)
        a.metric(s["metrik"].capitalize(), _sayi(s["gercek_model"]),
                 help="Modelin gerçek verideki sonucu")
        b.metric(f"Referans: {s['referans_adi']}", _sayi(s["gercek_referans"]),
                 help="Eğitim gerektirmeyen en güçlü basit yöntem")
        st.caption(f"Fark {_fark(s)} (%95 güven aralığı)")
        st.markdown(f"**Nerede kullanılıyor:** {s['web']}")
        if s.get("not"):
            st.caption(s["not"])

if basarili:
    fig = go.Figure()
    for s in basarili:
        f, a, u = s["fark"], min(s["alt"], s["ust"]), max(s["alt"], s["ust"])
        fig.add_trace(go.Scatter(x=[f], y=[f"{s['id']} · {s['ad']}"], mode="markers",
                                 marker=dict(size=11, color=ortak.DURUM_RENK["iyi"]),
                                 error_x=dict(type="data", symmetric=False, array=[u - f], arrayminus=[f - a],
                                              color=ortak.DURUM_RENK["iyi"], thickness=2, width=6),
                                 showlegend=False,
                                 hovertemplate=f"{s['id']}: fark {f:+.3f} [{a:+.3f}, {u:+.3f}]<extra></extra>"))
    fig.add_vline(x=0, line=dict(width=1, color="gray"))
    fig.update_xaxes(title="← referans daha iyi · model daha iyi →")
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(ortak.tema(fig, 60 + 42 * len(basarili)), width="stretch")
    st.caption("Aralık tamamen 0'ın sağında: model, referanstan anlamlı biçimde iyi.")

    sec = st.selectbox("Ayrıntı", [s["id"] for s in basarili],
                       format_func=lambda i: next(f"{s['id']} · {s['ad']}" for s in basarili if s["id"] == i))
    s = next(x for x in basarili if x["id"] == sec)
    sol, sag = st.columns(2)
    with sol:
        st.markdown(f"**Yöntem:** {s['yontem']}")
        st.markdown(f"[Model kartı]({s['kart']}) (depoda: `{s['kart']}`)")
    with sag:
        if s.get("tohumlar"):
            tt = pd.DataFrame(s["tohumlar"]).T.rename_axis("tohum").reset_index()
            st.markdown("**Üç sahte veri tohumunda gerçek sonuç:**")
            st.dataframe(tt, hide_index=True, width="stretch",
                         column_config={c: st.column_config.NumberColumn(format="%.3f")
                                        for c in ("model", "referans", "fark", "alt", "ust")})

# --- Geçemeyen testler: gizlenmez, ama arka planda
with st.expander(f"Arayüzde kullanılmayan testler ({len(diger)})"):
    st.caption("Bu modeller gerçek testte referansı anlamlı geçemedi; panelde ilgili yerde referans yöntem kullanılır "
               "(ör. iade riski için ürünün kendi geçmiş iade oranı, stok için geçen haftanın satış hızı).")
    t = pd.DataFrame([{"görev": s["id"], "soru": s["soru"], "ölçüt": s["metrik"], "model": s["gercek_model"],
                       "referans": f"{s['referans_adi']}: {_sayi(s['gercek_referans'])}", "fark [%95 GA]": _fark(s)}
                      for s in diger])
    st.dataframe(t, hide_index=True, width="stretch",
                 column_config={"model": st.column_config.NumberColumn(format="%.3f"),
                                "soru": st.column_config.TextColumn(width="large")})
    st.caption("WAPE'de (talep) düşük değer iyidir. Diğer ölçütlerde yüksek değer iyidir.")
    with st.expander("Yorum: bütün modellerden çıkan dersler"):
        st.markdown(ortak.dogrulama_yorumu())

ortak.karar_kutusu("Bu sonuçlar panelde nasıl kullanılıyor?", [
    "Gerçekte doğrulanan beden önerisi (F2-04C, F3-04) beden önericide ve soru cevaplarında kullanılır.",
    "Geçemeyen modellerin çıktıları panelde gösterilmez; yerlerinde basit referans yöntemler kullanılır.",
    "Her tavsiyenin güven düzeyi bu doğrulama sonuçlarına bağlıdır (Aksiyon Planı).",
])
