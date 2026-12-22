"""Tavsiye etki takibi testleri (F3-06): metrik filtresi, kayıtlar, fark içinde fark, plasebo bandı, karar."""
import numpy as np
import pandas as pd
import pytest

from analiz import metrikler as m
from tavsiye import etki_takibi as e
from tavsiye import kurallar

VERI = "sahte"


@pytest.fixture(scope="module")
def cok_satan():
    """Sahte verinin en çok satan ürünü ve veri aralığının ortasında bir uygulama tarihi."""
    urun = m.hesapla("satilan_adet", VERI, kirilim="model_kodu").index[0]
    bas, bit = m.veri_araligi(VERI)
    return urun, bas + (bit - bas) / 2


@pytest.fixture
def gecici(tmp_path, monkeypatch):
    monkeypatch.setattr(e, "CIKTILAR", tmp_path)
    return tmp_path


# ====================================================
# 1) METRİK FİLTRESİ (analiz/metrikler.py)
# ====================================================

def test_filtre_kirilimla_ayni_sayiyi_verir(cok_satan):
    urun, _ = cok_satan
    for ad in ("ciro_net", "iade_orani", "ortalama_puan"):
        kirilim = m.hesapla(ad, VERI, kirilim="model_kodu").dropna()
        k = urun if urun in kirilim.index else kirilim.index[0]
        assert m.hesapla(ad, VERI, filtre={"model_kodu": [k]}) == pytest.approx(kirilim[k]), ad


def test_haric_tamamlayicidir(cok_satan):
    urun, _ = cok_satan
    f = {"model_kodu": [urun]}
    hepsi = m.hesapla("ciro_net", VERI)
    assert m.hesapla("ciro_net", VERI, filtre=f) + m.hesapla("ciro_net", VERI, filtre=f, haric=True) == \
        pytest.approx(hepsi)


def test_gecersiz_filtre_reddedilir():
    with pytest.raises(ValueError):
        m.hesapla("ciro_net", VERI, filtre={"musteri_id": ["x"]})


# ====================================================
# 2) KAYITLAR
# ====================================================

def test_kaydet_ve_sil(gecici):
    t = {"id": "a:1", "tur": "kalip_uyarisi", "baslik": "b", "etki_tl": 100.0, "ilgili": {"model_kodu": ["x"]}}
    k = e.kaydet(VERI, t)
    assert k["uygulama_tarihi"] == str(m.veri_araligi(VERI)[1].date())         # varsayılan: verinin son günü
    assert set(e.kayitlar(VERI)) == {"a:1"}
    e.sil(VERI, "a:1")
    e.sil(VERI, "yok")                                                           # olmayanı silmek hata vermez
    assert e.kayitlar(VERI) == {}


def test_bozuk_kayit_dosyasi_bos_sayilir(gecici):
    (gecici / VERI).mkdir()
    (gecici / VERI / "etki_kayitlari.json").write_text("{bozuk", encoding="utf-8")
    assert e.kayitlar(VERI) == {}


def test_her_kural_turunun_izlenen_metrigi_var():
    for kural in kurallar.KURALLAR:
        assert kural.__name__ in e.IZLENEN, kural.__name__
    assert set(e.IZLENEN.values()) <= set(m.METRIKLER)


# ====================================================
# 3) ÖLÇÜM
# ====================================================

def test_yeni_uygulama_bekliyor():
    bit = m.veri_araligi(VERI)[1]
    s = e.olc(VERI, e.kayit_olustur({"id": "x", "tur": "stok_tukenme", "baslik": "b", "ilgili": {}}, bit))
    assert s["durum"] == "bekliyor" and pd.Timestamp(s["olculebilir_tarih"]) > bit
    assert s["fark"] is None and s["gerceklesen_tl"] is None


def test_urun_tavsiyesinde_fark_icinde_fark(cok_satan):
    urun, t0 = cok_satan
    f = e.kontrol_filtresi({"model_kodu": [urun]}, "satilan_adet")
    assert f == {"model_kodu": [urun]}
    fark, a = e.fark_hesapla(VERI, "satilan_adet", t0, f)
    assert fark == pytest.approx(a["degisim"] - a["kontrol_degisim"])
    (ob, obt), (sb, sbt) = e._pencereler(t0, e.pencere("satilan_adet"))
    assert a["once"] == m.hesapla("satilan_adet", VERI, ob, obt, filtre=f)
    assert obt < sb and (sbt - sb).days + 1 == e.pencere("satilan_adet")      # pencereler çakışmaz, eşit uzun


def test_magaza_tavsiyesinde_kontrol_yok(cok_satan):
    _, t0 = cok_satan
    assert e.kontrol_filtresi({}, "katki_marji") is None
    assert e.kontrol_filtresi({"model_kodu": ["x"]}, "medyan_cevap_suresi_dk") == {"model_kodu": ["x"]}
    fark, a = e.fark_hesapla(VERI, "katki_marji", t0)
    assert fark == pytest.approx(a["sonra"] - a["once"]) and np.isnan(a["kontrol_degisim"])


def test_gecmis_uygulama_olculur(cok_satan):
    urun, t0 = cok_satan
    k = e.kayit_olustur({"id": "y", "tur": "yuksek_iade_riski", "baslik": "b", "etki_tl": 500.0,
                         "ilgili": {"model_kodu": [urun]}}, t0)
    s = e.olc(VERI, k)
    assert s["durum"] in ("olumlu", "olumsuz", "belirsiz", "yetersiz_veri")
    assert s["kontrol"] == "mağazanın geri kalanı" and s["gerceklesen_tl"] is not None


def test_plasebo_bandi_sifiri_kapsar():
    """Hiçbir şey yapılmamışken fark sıfır civarında olmalı: yöntemin yanlış alarm vermediğinin kontrolü."""
    b = e.plasebo_bandi(VERI, "katki_marji", n=40)
    assert b is not None and b["alt"] < 0 < b["ust"] and b["n"] == 40
    assert abs(b["medyan"]) < (b["ust"] - b["alt"]) / 4
    assert e.plasebo_bandi(VERI, "katki_marji", n=40) == b                      # sabit tohum: tekrarlanabilir


def test_karar():
    band = {"alt": -0.05, "ust": 0.05}
    assert e.karar("iade_orani", -0.10, band) == "olumlu"                      # iade oranı düştü: iyi yön
    assert e.karar("iade_orani", 0.10, band) == "olumsuz"
    assert e.karar("satilan_adet", 0.10, band) == "olumlu"
    assert e.karar("satilan_adet", 0.01, band) == "belirsiz"
    assert e.karar("satilan_adet", np.nan, band) == "yetersiz_veri"
    assert e.karar("satilan_adet", 0.10, None) == "belirsiz"


def test_gerceklesen_tl_zarar_eden_urunde_mevsimi_dogru_yonde_duser(monkeypatch):
    """Mağaza %10 büyürken zarar eden ürünün zararı da %10 büyüdüyse tavsiyenin etkisi sıfırdır."""
    degerler = {(False, "once"): -100.0, (False, "sonra"): -110.0, (True, "once"): 1000.0, (True, "sonra"): 1100.0}
    t0 = pd.Timestamp("2026-06-01")

    def sahte_hesapla(ad, veri, b, e_, filtre=None, haric=False):
        return degerler[(haric, "once" if pd.Timestamp(e_) <= t0 else "sonra")]

    monkeypatch.setattr(e.m, "hesapla", sahte_hesapla)
    assert e.gerceklesen_tl(VERI, t0, {"model_kodu": ["x"]}) == pytest.approx(0)
    degerler[(False, "sonra")] = -90.0                         # zarar azaldı: mevsime rağmen olumlu etki
    assert e.gerceklesen_tl(VERI, t0, {"model_kodu": ["x"]}) > 0
