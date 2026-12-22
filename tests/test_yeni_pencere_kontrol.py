"""F2-14 hazırlık kontrolü: eksiksiz veriyi geçirir, eksik/yanlı veriyi reddeder (sahte veriyle)."""
import pandas as pd

from hazirlama.ortak import VERI, hepsini_oku
from hazirlama.yeni_pencere_kontrol import kontrol


def _sahte():
    return hepsini_oku(VERI / "sahte")


def test_eksiksiz_veri_gecer():
    t = _sahte()
    sonuc = kontrol(t, baslangic=pd.Timestamp("2026-07-16"))
    basarisiz = [a for a, tamam, _ in sonuc if not tamam]
    assert basarisiz == ["eski pencereyle örtüşme yok"]    # sahte veri 2024'te başlar; bu koşul gerçek için


def test_bos_tablo_reddedilir():
    t = _sahte()
    t["iadeler"] = t["iadeler"].iloc[0:0]
    sonuc = {a: tamam for a, tamam, _ in kontrol(t, baslangic=pd.Timestamp("2026-07-16"))}
    assert not sonuc["tablolar dolu"]


def test_barkodsuz_satir_ve_sifir_stok_reddedilir():
    t = _sahte()
    t["siparis_satirlari"] = t["siparis_satirlari"].assign(barkod=pd.NA)
    t["urunler"] = t["urunler"].assign(stok=0)
    sonuc = {a: tamam for a, tamam, _ in kontrol(t, baslangic=pd.Timestamp("2026-07-16"))}
    assert not sonuc["satırlarda barkod var"]
    assert not sonuc["stok bilgisi dolu"]


def test_ilk_haftalari_kesilmis_cekim_reddedilir():
    t = _sahte()
    s = t["siparisler"]
    ilk = s.siparis_tarihi.min()
    t["siparisler"] = s[~((s.siparis_tarihi >= pd.Timestamp("2026-07-16"))
                          & (s.siparis_tarihi < pd.Timestamp("2026-07-30")) & (s.index % 10 != 0))]
    sonuc = {a: tamam for a, tamam, _ in kontrol(t, baslangic=pd.Timestamp("2026-07-16"))}
    assert ilk < pd.Timestamp("2026-07-16")
    assert not sonuc["çekim ilk haftalarda kesilmemiş"]
