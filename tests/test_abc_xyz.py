"""F2-13 – Ürün gelir payları ve ABC eşikleri."""

from unittest import TestCase

from analiz.abc_xyz import abc_analizi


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
