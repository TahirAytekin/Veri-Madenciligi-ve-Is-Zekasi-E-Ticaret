"""Web uygulaması testleri (F5): her sayfa uygulamanın gezinmesi içinde, sahte veriyle hatasız açılmalı.

Streamlit AppTest tarayıcı açmadan çalıştırır. Sayfalar durum raporu ve tavsiyeleri hesapladığı için ilk açılış
birkaç saniye sürer.
"""
import json

import pytest
from streamlit.testing.v1 import AppTest

from hazirlama.ortak import PROJE
from modeller.ortak.degerlendir import CIKTILAR
from web import ortak

UYGULAMA = PROJE / "web" / "app.py"          # mutlak yol: Streamlit ≥ 1.6x göreli yolu test dosyasına göre çözer
SAYFALAR = ["genel_bakis", "aksiyon_plani", "urunler", "iade_beden", "talep_stok", "finans_senaryo", "musteri_sesi",
            "model_dogrulama"]


@pytest.fixture(scope="module")
def uygulama():
    at = AppTest.from_file(str(UYGULAMA), default_timeout=300)
    at.session_state["veri"] = "sahte"
    at.run()
    assert not at.exception
    return at


@pytest.mark.parametrize("sayfa", SAYFALAR)
def test_sayfa_acilir(uygulama, sayfa):
    uygulama.switch_page(f"sayfalar/{sayfa}.py").run()
    assert not uygulama.exception, [str(e.value) for e in uygulama.exception]
    assert uygulama.title and (uygulama.metric or uygulama.info)      # çıktı yoksa gösterge yerine bilgi notu


def test_yapildi_isareti_kaydedilir(uygulama):
    yol = CIKTILAR / "sahte" / "yapilanlar.json"
    etki = CIKTILAR / "sahte" / "etki_kayitlari.json"           # F3-06: işaret uygulama tarihiyle de kaydedilir
    onceler = {p: p.read_text(encoding="utf-8") if p.exists() else None for p in (yol, etki)}
    try:
        uygulama.switch_page("sayfalar/aksiyon_plani.py").run()
        kutu = uygulama.checkbox[0]
        isaretlendi = not kutu.value
        kutu.check().run() if isaretlendi else kutu.uncheck().run()
        assert not uygulama.exception
        assert yol.exists() and isinstance(json.loads(yol.read_text(encoding="utf-8")), list)
        kayitlar = json.loads(etki.read_text(encoding="utf-8")) if etki.exists() else {}
        assert (len(kayitlar) > 0) == isaretlendi
        assert not uygulama.exception and uygulama.subheader[-1].value == "Uygulanan tavsiyelerin etkisi"
    finally:                                                    # testin izini bırakma
        for p, once in onceler.items():
            if once is None:
                p.unlink(missing_ok=True)
            else:
                p.write_text(once, encoding="utf-8")


def test_siparis_listesi_dugmesi(uygulama):
    uygulama.switch_page("sayfalar/talep_stok.py").run()
    assert not uygulama.exception
    dugme = [d for d in uygulama.get("download_button") if "Sipariş listesini indir" in d.proto.label]
    assert len(dugme) == 1


def test_siparis_listesi_icerigi():
    import pandas as pd
    t = pd.DataFrame({"ürün": ["a", "b", "c"], "model_kodu": ["A", "B", "C"], "kategori": ["x", "x", "y"],
                      "stok": [5, 50, 2], "haftalik_hiz": [2.04, 1.0, 3.0], "stok_hafta": [2.5, 50.0, 0.7],
                      "tukenme_tarihi": ["2026-01-10", "2027-01-01", "2026-01-03"], "siparis": [13, 0, 25]})
    s = ortak.siparis_listesi(t)
    assert s["model kodu"].tolist() == ["C", "A"]                   # siparişi olmayan yok; önce tükenecek başta
    assert s["önerilen sipariş"].tolist() == [25, 13] and s["haftalık satış hızı"].tolist() == [3.0, 2.0]
    assert "ürün" in s.to_csv(index=False).encode("utf-8-sig").decode("utf-8-sig")   # Excel için BOM'lu UTF-8


def test_urun_filtresi_ve_karti(uygulama):
    uygulama.switch_page("sayfalar/urunler.py").run()
    uygulama.multiselect[0].select("sorunlu").run()
    assert not uygulama.exception
    urun = uygulama.selectbox[-1]
    urun.select_index(len(urun.options) - 1).run()
    assert not uygulama.exception


def test_urun_segmentleri_liste_ve_karti_birlikte_filtreler():
    at = AppTest.from_file(str(UYGULAMA), default_timeout=300)
    at.session_state["veri"] = "sahte"
    at.run()
    at.switch_page("sayfalar/urunler.py").run()
    assert not at.exception
    tumu = at.dataframe[0].value
    at.multiselect(key="urun_abc").set_value(["A"])
    for sinif in ("X", "Z"):
        at.multiselect(key="urun_xyz").set_value([sinif]).run()
        assert not at.exception
        beklenen = tumu[(tumu.ABC == "A") & (tumu.XYZ == sinif)]
        assert len(beklenen) > 0
        assert set(at.dataframe[0].value.model_kodu) == set(beklenen.model_kodu)
        assert len(at.selectbox[-1].options) == len(beklenen)
        assert any(f"**A{sinif}**" in m.value for m in at.markdown)

    at.multiselect(key="urun_abc").set_value([])
    at.multiselect(key="urun_xyz").set_value(["Yetersiz geçmiş"]).run()
    assert not at.exception
    assert any("12 tam hafta gerekir" in i.value for i in at.info)


def test_urun_segmenti_bos_sonuctan_sonra_listeyi_geri_getirir():
    at = AppTest.from_file(str(UYGULAMA), default_timeout=300)
    at.session_state["veri"] = "sahte"
    at.run()
    at.switch_page("sayfalar/urunler.py").run()
    assert not at.exception
    tumu = at.dataframe[0].value
    # Satış olmayan 12 tam hafta, gözlem sayısının yetersiz olmasından ayrı tutulmalı.
    at.multiselect(key="urun_xyz").set_value(["Satış yok"]).run()
    assert not at.exception
    assert any("teslim edilen satış yok" in i.value for i in at.info)
    assert (at.dataframe[0].value.XYZ == "Satış yok").all()

    # Demo verisinde C grubunda düzenli satış yapan ürün yok.
    at.multiselect(key="urun_abc").set_value(["C"])
    at.multiselect(key="urun_xyz").set_value(["X"]).run()
    assert not at.exception
    assert any("Bu filtrelere uyan ürün yok" in i.value for i in at.info)
    assert not at.dataframe and not any(s.label == "Ürün" for s in at.selectbox)

    at.multiselect(key="urun_abc").set_value([])
    at.multiselect(key="urun_xyz").set_value([]).run()
    assert not at.exception
    assert set(at.dataframe[0].value.model_kodu) == set(tumu.model_kodu)
    assert len(at.selectbox[-1].options) == len(tumu)


def test_filtre_bos_secimde_hepsi():
    import pandas as pd
    s = pd.Series(["a", "b"])
    assert ortak.filtre(s, []).all() and ortak.filtre(s, ["a"]).tolist() == [True, False]


def test_beden_onerici(uygulama):
    uygulama.switch_page("sayfalar/iade_beden.py").run()
    uygulama.number_input[0].set_value(175).run()
    uygulama.number_input[1].set_value(80).run()
    assert not uygulama.exception
    assert any("Önerilen beden" in x.value for x in uygulama.markdown)


def test_senaryo_kaydiricisi(uygulama):
    uygulama.switch_page("sayfalar/finans_senaryo.py").run()
    uygulama.slider[0].set_value(30).run()                         # beden iadeleri %30 azalırsa
    assert not uygulama.exception
    assert any("artar" in x.value for x in uygulama.success)
    uygulama.slider[2].set_value(10).run()                         # %10 ek indirim → başa baş
    assert any("Başa baş" in x.value for x in uygulama.info)


def test_cevap_onerici_sablon(uygulama):
    uygulama.switch_page("sayfalar/musteri_sesi.py").run()
    uygulama.text_area[0].input("165 boy 58 kilo hangi beden olur").run()
    if not uygulama.toggle[0].disabled:                           # anahtar yoksa düğme zaten kapalı (CI)
        uygulama.toggle[0].set_value(False).run()                  # API kullanma
    uygulama.button[0].click().run()
    assert not uygulama.exception
    assert uygulama.code and "beden" in uygulama.code[0].value


def test_asistan_sohbeti(monkeypatch):
    """API'ye istek atmadan: sor() yerine sahte cevap; her tur bir kez sorulmalı, mesajlar çoğalmamalı."""
    from asistan import sohbet
    sorulan = []

    def sahte_sor(self, soru, gecmis=None, akis=None):
        sorulan.append((soru, gecmis))
        if akis:
            akis("cevap ")
        return {"cevap": f"cevap: {soru}", "araclar": [{"ad": "metrik_hesapla", "girdi": {"metrik": "iade_orani"},
                                                        "hata": False}],
                "durum": "end_turn", "kullanim": {}, "maliyet_usd": 0.001, "sure_sn": 0.1, "model": self.model,
                "mesajlar": [{"role": "user", "content": soru}]}

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setattr(sohbet.Asistan, "sor", sahte_sor)
    at = AppTest.from_file(str(UYGULAMA), default_timeout=300)
    at.session_state["veri"] = "sahte"
    at.run()
    at.switch_page("sayfalar/asistan.py").run()
    at.chat_input[0].set_value("soru 1").run()
    assert not at.exception and len(at.chat_message) == 2
    at.chat_input[0].set_value("soru 2").run()
    assert len(at.chat_message) == 4 and len(sorulan) == 2
    assert sorulan[1][1] == [{"role": "user", "content": "soru 1"}]      # çok turlu: önceki mesajlar gider


def test_asistan_grafigi_cizer(monkeypatch):
    """grafik_ciz sonucu panelde grafik olarak çizilir (API'siz)."""
    from asistan import sohbet

    def sahte_sor(self, soru, gecmis=None, akis=None):
        g = {"tur": "cizgi", "baslik": "Aylık satış", "x": ["2026-08", "2026-09"], "y": [100.0, 120.0],
             "y_ad": "Net satış", "birim": "TL", "not": "son nokta yarım dönem"}
        return {"cevap": "Satış arttı.", "araclar": [{"ad": "grafik_ciz", "girdi": {}, "hata": False, "grafik": g}],
                "durum": "end_turn", "kullanim": {}, "maliyet_usd": 0.0, "sure_sn": 0.1, "model": self.model,
                "mesajlar": []}

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setattr(sohbet.Asistan, "sor", sahte_sor)
    at = AppTest.from_file(str(UYGULAMA), default_timeout=300)
    at.session_state["veri"] = "sahte"
    at.run()
    at.switch_page("sayfalar/asistan.py").run()
    at.chat_input[0].set_value("satışı çiz").run()
    assert not at.exception
    assert len(at.get("plotly_chart")) == 1
    assert any("yarım dönem" in c.value for c in at.caption)


def test_internet_demosunda_asistan_ve_claude_kapali(monkeypatch):
    """DEMO=1: anahtar olsa bile asistan sohbeti ve Claude ile cevap kapalı (herkes anahtarı kullanmasın)."""
    monkeypatch.setenv("DEMO", "1")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    at = AppTest.from_file(str(UYGULAMA), default_timeout=300)
    at.session_state["veri"] = "sahte"
    at.run()
    assert any("Demo" in x.value for x in at.sidebar.info)
    at.switch_page("sayfalar/asistan.py").run()
    assert not at.exception and not at.chat_input and any("kapalı" in x.value for x in at.info)
    at.switch_page("sayfalar/musteri_sesi.py").run()
    assert not at.exception and at.toggle[0].disabled


def test_uyari_listesi_genel_bakista(uygulama):
    """F3-07: uyarilar.json varsa Genel Bakış'ta 🔔 listesi çıkar; yoksa bölüm hiç görünmez."""
    yol = CIKTILAR / "sahte" / "uyarilar.json"
    once = yol.read_text(encoding="utf-8") if yol.exists() else None
    try:
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(json.dumps([{"id": "t1", "baslik": "Test uyarısı", "aksiyon": "Test aksiyonu",
                                    "ilk_gorulme": "2026-10-01", "yeni": True}], ensure_ascii=False),
                       encoding="utf-8")
        uygulama.switch_page("sayfalar/genel_bakis.py").run()
        assert not uygulama.exception, [str(e.value) for e in uygulama.exception]
        assert any("Stok ve iade uyarıları: 1 (1 yeni)" in x.label for x in uygulama.expander)
        yol.unlink()
        uygulama.switch_page("sayfalar/genel_bakis.py").run()
        assert not uygulama.exception
        assert not any("Stok ve iade uyarıları" in x.label for x in uygulama.expander)
    finally:                                                    # testin izini bırakma
        if once is None:
            yol.unlink(missing_ok=True)
        else:
            yol.write_text(once, encoding="utf-8")


def test_demo_uyari_adimini_uretir():
    """İnternet demosu ciktilar/ olmadan açılır: uyarılar da demo adımlarında olmalı (yoksa 🔔 listesi boş kalır)."""
    import calistir
    from web import demo
    assert "uyari" in demo.DEMO_ADIMLARI
    assert set(demo.DEMO_ADIMLARI) <= set(calistir.ADIMLAR)
