"""F2-13 – Ürün kartlarındaki son 90 günlük net satışa göre ABC analizi."""

import pandas as pd


def abc_analizi(kartlar):
    """Model kodu indeksli tablo döndürür. Paylar 0–1 aralığındadır.

    Pozitif net satışları büyükten küçüğe toplarız. %80'i tamamlayan grup A,
    %95'i tamamlayan grup B içinde kalır. Eşit cirolar birlikte değerlendirilir.
    Pozitif satışı olmayan ürünlerin pay ve sınıf alanları boş kalır.
    """
    gelir = pd.Series(
        {kod: kart["satis"]["ciro_90"] for kod, kart in kartlar.items()},
        dtype="float64", name="ciro_90",
    ).rename_axis("model_kodu")
    tablo = gelir.sort_values(ascending=False, kind="stable").to_frame()
    kurus = (tablo.ciro_90 * 100).round()
    pozitif = kurus[kurus.gt(0) & kurus.lt(float("inf"))].astype("int64")
    toplam = pozitif.sum()
    tablo["gelir_payi"] = pozitif / toplam if toplam else float("nan")
    tablo["abc"] = pd.Series(index=tablo.index, dtype="string")
    if toplam:
        gruplar = pozitif.groupby(pozitif, sort=False).sum()
        onceki = gruplar.cumsum() - gruplar
        siniflar = pd.Series("C", index=gruplar.index, dtype="string")
        siniflar[onceki * 100 < toplam * 95] = "B"
        siniflar[onceki * 100 < toplam * 80] = "A"
        tablo["abc"] = pozitif.map(siniflar).reindex(tablo.index)
    return tablo
