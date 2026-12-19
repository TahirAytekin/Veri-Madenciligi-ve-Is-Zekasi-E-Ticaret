"""Uyarılar (F3-07): "yeni" işareti veri gününe bağlıdır."""
from types import SimpleNamespace

import pandas as pd

from tavsiye import uyari


def test_yeni_isareti(tmp_path, monkeypatch):
    gun, idler = ["2026-10-01"], ["a"]
    monkeypatch.setattr(uyari, "CIKTILAR", tmp_path)
    monkeypatch.setattr(uyari, "Baglam", lambda veri: None)
    monkeypatch.setattr(uyari.m, "veri_araligi", lambda veri: (None, pd.Timestamp(gun[0])))
    monkeypatch.setattr(uyari, "KURALLAR",
                        (lambda b: [SimpleNamespace(id=i, baslik=i, aksiyon=i) for i in idler],))
    assert uyari.calistir("sahte")[0]["yeni"]
    assert uyari.calistir("sahte")[0]["yeni"]                    # aynı veri: işaret kalır
    gun[0], idler[:] = "2026-10-02", ["a", "b"]
    assert [(u["id"], u["yeni"]) for u in uyari.calistir("sahte")] == [("b", True), ("a", False)]
