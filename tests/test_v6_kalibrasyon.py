"""Sahte v6 kalibrasyon dosyası tutarlı mı (üretici çalıştırılmadan)."""
import json
import re
from pathlib import Path

import pytest

PROJE = Path(__file__).resolve().parents[1]
JSON = PROJE / "hazirlama" / "v6_kalibrasyon.json"


@pytest.fixture(scope="module")
def kal():
    return json.loads(JSON.read_text(encoding="utf-8"))


def _kategoriler():
    kaynak = (PROJE / "hazirlama" / "sahte_veri_uret.py").read_text(encoding="utf-8")
    blok = kaynak[kaynak.index("KATEGORILER = ["):kaynak.index("]\nKAT = ")]
    return set(re.findall(r'^\s+\("([^"]+)",', blok, flags=re.M))


def test_her_kategori_kalibrasyonda_var(kal):
    kat = _kategoriler()
    assert len(kat) == 22
    assert set(kal["talep"]) == kat and set(kal["fiyat"]) == kat and set(kal["hedef_adet_payi"]) == kat


def test_hedef_paylar_yuzde_100(kal):
    assert abs(sum(kal["hedef_adet_payi"].values()) - 100) < 0.5


def test_fiyat_araliklari_gecerli_ve_agirliklar_pozitif(kal):
    assert all(lo < hi for lo, hi in kal["fiyat"].values())
    assert all(w > 0 for w in kal["talep"].values())
