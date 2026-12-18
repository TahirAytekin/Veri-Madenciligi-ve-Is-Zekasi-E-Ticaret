"""F2-13 – Gelir payı, satış düzeni ve ürün segmentleri."""

from unittest import TestCase

import pandas as pd

from analiz.abc_xyz import abc_analizi, urun_segmentleri, xyz_analizi


def kartlar(**gelirler):
    return {kod: {"satis": {"ciro_90": tutar}} for kod, tutar in gelirler.items()}


class TestABC(TestCase):
    def test_tam_esikler(self):
        sonuc = abc_analizi(kartlar(c=5, a=80, b=15))
        self.assertEqual(sonuc.index.tolist(), ["a", "b", "c"])
        self.assertEqual(sonuc.abc.tolist(), ["A", "B", "C"])
        self.assertEqual(sonuc.gelir_payi.tolist(), [0.8, 0.15, 0.05])

    def test_esigi_gecen_esit_urunler_ayrilmaz(self):
        sonuc = abc_analizi(kartlar(a=70, b=12, c=12, d=5, e=1))
        self.assertEqual(sonuc.abc.tolist(), ["A", "A", "A", "B", "C"])

    def test_tek_pozitif_urun(self):
        sonuc = abc_analizi(kartlar(a=10, b=0, c=-5, d=None))
        self.assertEqual(sonuc.loc["a", "abc"], "A")
        self.assertEqual(sonuc.loc["a", "gelir_payi"], 1)
        self.assertTrue(sonuc.loc[["b", "c", "d"], ["abc", "gelir_payi"]].isna().all().all())

    def test_bos_ve_satissiz_portfoy(self):
        self.assertTrue(abc_analizi({}).empty)
        sonuc = abc_analizi(kartlar(a=0, b=-20))
        self.assertTrue(sonuc[["abc", "gelir_payi"]].isna().all().all())


def seri(kod, adetler):
    haftalar = pd.date_range(end="2026-12-07", periods=len(adetler), freq="7D")
    return pd.DataFrame({"model_kodu": kod, "hafta": haftalar, "adet": adetler})


class TestXYZ(TestCase):
    def test_ayni_ortalama_farkli_satis_duzeni(self):
        haftalik = pd.concat([seri("a", [10] * 12), seri("b", [2, 18] * 6), seri("c", [0, 0, 30] * 4)])
        sonuc = xyz_analizi(haftalik)
        self.assertEqual(sonuc.haftalik_ortalama.tolist(), [10, 10, 10])
        self.assertEqual(sonuc.xyz.tolist(), ["X", "Y", "Z"])
        self.assertAlmostEqual(sonuc.loc["b", "cv"], 0.8)

    def test_esikler_dahil(self):
        sonuc = xyz_analizi(pd.concat([seri("a", [5, 15] * 6), seri("b", [0, 20] * 6)]))
        self.assertEqual(sonuc.cv.tolist(), [0.5, 1.0])
        self.assertEqual(sonuc.xyz.tolist(), ["X", "Y"])

    def test_sadece_son_12_ortak_hafta(self):
        eski = seri("eski", [9] * 13).iloc[:-1]
        guncel = seri("guncel", [500] + [2] * 12).iloc[::-1]
        sonuc = xyz_analizi(pd.concat([eski, guncel]))
        self.assertEqual(sonuc.loc["guncel", "cv"], 0)
        self.assertEqual(sonuc.loc["eski", "hafta_sayisi"], 11)
        self.assertEqual(sonuc.loc["eski", "xyz_durum"], "Yetersiz geçmiş")

    def test_satis_yok_ve_eksik_gecmis(self):
        haftalik = pd.concat([seri("a", [0] * 12), seri("b", [3] * 11), seri("c", [None] + [1] * 11)])
        sonuc = xyz_analizi(haftalik)
        self.assertTrue(sonuc[["cv", "xyz"]].isna().all().all())
        self.assertEqual(sonuc.xyz_durum.tolist(), ["Satış yok", "Yetersiz geçmiş", "Yetersiz geçmiş"])

    def test_kartlar_korunur_eksik_sinifa_segment_verilmez(self):
        haftalik = pd.concat([seri("a", [2] * 12), seri("c", [1] * 12), seri("d", [1] * 12)])
        sonuc = urun_segmentleri(kartlar(b=20, a=80, c=0), haftalik)
        self.assertEqual(sonuc.index.tolist(), ["a", "b", "c"])
        self.assertEqual(sonuc.loc["a", "segment"], "AX")
        self.assertTrue(sonuc.loc[["b", "c"], "segment"].isna().all())
        self.assertEqual(sonuc.loc["b", "hafta_sayisi"], 0)

    def test_bos_haftalik_seri(self):
        sonuc = urun_segmentleri(kartlar(a=100), seri("a", []))
        self.assertEqual(sonuc.loc["a", "xyz_durum"], "Yetersiz geçmiş")
        self.assertTrue(pd.isna(sonuc.loc["a", "segment"]))
