"""F2-13 – Net satış gelirine göre ABC ve haftalık satış düzenine göre XYZ analizi."""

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


def xyz_analizi(haftalik):
    """F2-05 haftalik_seri çıktısındaki son 12 tam haftayı tüm modeller için birlikte inceler.

    Satışsız hafta sıfırdır. Eksik gözlem, özellikle ilk satıştan önceki hafta, sıfıra çevrilmez.
    Değişim katsayısı (CV) dönemin standart sapmasının haftalık ortalamaya oranıdır.
    """
    adetler = haftalik.pivot(index="model_kodu", columns="hafta", values="adet")
    if not haftalik.empty:
        haftalar = pd.date_range(end=haftalik["hafta"].max(), periods=12, freq="7D")
        adetler = adetler.reindex(columns=haftalar)

    adetler = adetler.where((adetler >= 0) & (adetler < float("inf")))
    sonuc = pd.DataFrame(index=adetler.index)
    sonuc["hafta_sayisi"] = adetler.count(axis=1)
    ortalama = adetler.mean(axis=1, skipna=False)
    sonuc["haftalik_ortalama"] = ortalama
    sonuc["cv"] = adetler.std(axis=1, ddof=0, skipna=False) / ortalama.where(ortalama > 0)

    cv = sonuc["cv"]
    sonuc["xyz"] = pd.Series(index=sonuc.index, dtype="string")
    sonuc.loc[cv <= 0.5, "xyz"] = "X"
    sonuc.loc[(cv > 0.5) & (cv <= 1), "xyz"] = "Y"
    sonuc.loc[cv > 1, "xyz"] = "Z"
    sonuc["xyz_durum"] = "Hesaplandı"
    sonuc.loc[ortalama == 0, "xyz_durum"] = "Satış yok"
    sonuc.loc[sonuc["hafta_sayisi"] < 12, "xyz_durum"] = "Yetersiz geçmiş"
    return sonuc


def urun_segmentleri(kartlar, haftalik):
    """ABC sırasını korur. İki sınıf da biliniyorsa AX, BY gibi ortak bir kod üretir."""
    tablo = abc_analizi(kartlar).join(xyz_analizi(haftalik), how="left")
    tablo["hafta_sayisi"] = tablo["hafta_sayisi"].fillna(0).astype(int)
    tablo["xyz_durum"] = tablo["xyz_durum"].fillna("Yetersiz geçmiş")
    tablo["segment"] = tablo["abc"] + tablo["xyz"]
    return tablo
