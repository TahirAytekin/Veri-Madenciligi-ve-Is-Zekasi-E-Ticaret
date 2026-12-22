"""Tavsiye etki takibi (F3-06): uygulanan bir tavsiye gerçekten işe yaradı mı?

    python -m tavsiye.etki_takibi --veri gercek                  # "yapıldı" işaretlenen tavsiyelerin ölçümü
    python -m tavsiye.etki_takibi --veri sahte --deneme 2026-05-01   # bugünkü planı o tarihte uygulanmış say (deneme)

Aksiyon Planı'nda bir tavsiye "yapıldı" işaretlenince kaydedilir: tavsiyenin kendisi ve uygulama tarihi (o anki verinin
son günü; gerçek veri her gün güncellendiği için bugüne denk gelir). Her tavsiye türü için bir metrik izlenir (IZLENEN):

    önce  = uygulamadan önceki n gün        sonra = uygulamadan sonraki n gün      (n = PENCERE, metriğe göre)
    ürün / kategori tavsiyesi:  fark = Δ ürün − Δ mağazanın geri kalanı   (fark içinde fark: mevsim, kampanya düşülür)
    mağaza tavsiyesi:           fark = Δ mağaza                           (kontrol yok; mevsim etkisi karışabilir)
    Δ: oran, puan ve sürede sonra − önce; adet ve TL'de göreli değişim (sonra / önce − 1)

Gürültü bandı (plasebo): hiçbir şey yapılmamış rastgele ürün ve tarihlerde aynı ölçüm tekrarlanır; plasebo farklarının
%90'ının düştüğü aralık. Gerçek fark bandın dışında ve iyi yöndeyse "olumlu", kötü yöndeyse "olumsuz", içindeyse
"belirsiz". Bu nedensellik kanıtı değildir (aynı dönemde başka şey de değişmiş olabilir); yön ve büyüklük göstergesidir.

Gerçekleşen TL: katkı payının uygulamadan sonraki aylık değişimi; ürün tavsiyesinde mağazanın geri kalanındaki göreli
değişim ürünün kendi katkısına uygulanıp düşülür (zarar eden üründe zarar da aynı oranda büyür).
Tavsiyedeki beklenen etkiyle (üst sınır) yan yana gösterilir.

Sayılar yalnızca analiz/metrikler.py ile hesaplanır. Kayıtlar: ciktilar/<veri>/etki_kayitlari.json; ölçüm:
ciktilar/<veri>/etki_takibi.json (ikisi de git'e girmez).
"""
import argparse
import json
from datetime import datetime

import numpy as np
import pandas as pd

from analiz import metrikler as m
from modeller.ortak.degerlendir import CIKTILAR

# ====================================================
# 1) AYARLAR
# ====================================================

# Tavsiye türü → izlenen metrik: aksiyonun doğrudan değiştirmesi beklenen sayı
IZLENEN = {
    "stok_tukenme": "satilan_adet",                    # stok yenilenince satış kesilmemeli
    "kalip_uyarisi": "iade_orani",
    "beden_onerici": "beden_kaynakli_iade_payi",
    "yuksek_iade_riski": "iade_orani",
    "zarar_eden_urun": "katki_marji",
    "iade_artisi": "iade_orani",
    "sikayetli_urun": "ortalama_puan",
    "marji_yiyen_indirim": "katki_marji",
    "kampanya_firsati": "satilan_adet",
    "geciken_cevap": "medyan_cevap_suresi_dk",
    "kargo_desisi": "katki_marji",
    "capraz_satis": "ciro_net",
    "sezon_hazirligi": "satilan_adet",
    "kayip_musteri": "tekrar_eden_musteri_orani",
}
VARSAYILAN_METRIK = "katki_marji"
PENCERE = {"iade_orani": 42, "beden_kaynakli_iade_payi": 42}   # iade oranı az örnekte hesaplanamaz: daha uzun pencere
VARSAYILAN_PENCERE = 28
GORELI = {"TL", "adet"}                    # bu birimlerde değişim göreli (%), diğerlerinde mutlak
PLASEBO_N, PLASEBO_DENEME, BAND = 60, 400, (0.05, 0.95)
TOHUM = 42
KONTROL_SUTUNLARI = ("model_kodu", "kategori")


def pencere(metrik):
    return PENCERE.get(metrik, VARSAYILAN_PENCERE)


def _bekleme(metrik):
    """İade içeren sayılar teslimden OLGUNLASMA_GUN gün sonra kesinleşir."""
    return m.OLGUNLASMA_GUN if metrik in ("iade_orani", "beden_kaynakli_iade_payi", "katki_payi", "katki_marji") \
        else 0


# ====================================================
# 2) KAYITLAR ("yapıldı" işaretleri)
# ====================================================

def _kayit_yolu(veri):
    return CIKTILAR / veri / "etki_kayitlari.json"


def kayitlar(veri):
    """{tavsiye id: kayıt}. Dosya yoksa veya bozuksa boş."""
    try:
        return json.loads(_kayit_yolu(veri).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _yaz(veri, k):
    yol = _kayit_yolu(veri)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(k, ensure_ascii=False, indent=2, default=float), encoding="utf-8")


def kayit_olustur(tavsiye, tarih):
    return {"id": tavsiye["id"], "tur": tavsiye["tur"], "baslik": tavsiye["baslik"],
            "ilgili": tavsiye.get("ilgili") or {}, "beklenen_tl": tavsiye.get("etki_tl"),
            "uygulama_tarihi": str(pd.Timestamp(tarih).date()),
            "isaretlenme": datetime.now().isoformat(timespec="seconds")}


def kaydet(veri, tavsiye, tarih=None):
    """Tavsiyeyi uygulandı olarak kaydeder. tarih verilmezse verinin son günü."""
    k = kayitlar(veri)
    k[tavsiye["id"]] = kayit_olustur(tavsiye, tarih if tarih is not None else m.veri_araligi(veri)[1])
    _yaz(veri, k)
    return k[tavsiye["id"]]


def sil(veri, tavsiye_id):
    k = kayitlar(veri)
    if k.pop(tavsiye_id, None) is not None:
        _yaz(veri, k)


# ====================================================
# 3) ÖLÇÜM
# ====================================================

def izlenen_metrik(tur):
    return IZLENEN.get(tur, VARSAYILAN_METRIK)


def kontrol_filtresi(ilgili, metrik):
    """Tavsiyenin ilgili olduğu ürün/kategori; metriğin çerçevesinde bu sütun yoksa None (mağaza düzeyi)."""
    gecerli = m.kirilimlar(metrik)
    for sutun in KONTROL_SUTUNLARI:
        if (ilgili or {}).get(sutun) and sutun in gecerli:
            return {sutun: list(ilgili[sutun])}
    return None


def _degisim(metrik, once, sonra):
    if once is None or sonra is None or np.isnan(once) or np.isnan(sonra):
        return np.nan
    if m.METRIKLER[metrik].birim in GORELI:
        return sonra / once - 1 if once > 0 else np.nan
    return sonra - once


def _pencereler(t0, n):
    t0 = pd.Timestamp(t0).normalize()
    return (t0 - pd.Timedelta(days=n - 1), t0), (t0 + pd.Timedelta(days=1), t0 + pd.Timedelta(days=n))


def fark_hesapla(veri, metrik, t0, filtre=None, n=None):
    """Uygulama tarihi t0 için (fark, ayrıntı). filtre varsa fark içinde fark (kontrol: filtre dışı mağaza)."""
    n = n or pencere(metrik)
    (ob, obt), (sb, sbt) = _pencereler(t0, n)

    def h(b, e, haric=False):
        return m.hesapla(metrik, veri, b, e, filtre=filtre, haric=haric)

    once, sonra = h(ob, obt), h(sb, sbt)
    d = _degisim(metrik, once, sonra)
    dk = _degisim(metrik, h(ob, obt, True), h(sb, sbt, True)) if filtre else np.nan
    fark = d - dk if filtre else d
    return fark, {"once": once, "sonra": sonra, "degisim": d, "kontrol_degisim": dk}


def gerceklesen_tl(veri, t0, filtre=None, n=VARSAYILAN_PENCERE):
    """Katkı payının uygulama sonrası aylık değişimi (TL/ay); ürün tavsiyesinde kontrol değişimi düşülür."""
    (ob, obt), (sb, sbt) = _pencereler(t0, n)

    def h(b, e, haric=False):
        return m.hesapla("katki_payi", veri, b, e, filtre=filtre, haric=haric)

    once, sonra = h(ob, obt), h(sb, sbt)
    beklenmedik = 0.0
    if filtre:
        ko, ks = h(ob, obt, True), h(sb, sbt, True)
        # mağazanın göreli değişimi ürünün kendi katkısına uygulanır: zarar eden üründe zarar da aynı oranda büyür
        beklenmedik = once * (ks / ko - 1) if ko > 0 else 0.0
    return (sonra - once - beklenmedik) * 30 / n


def plasebo_bandi(veri, metrik, sutun=None, n=PLASEBO_N, tohum=TOHUM):
    """Hiçbir şey yapılmamış rastgele tarih (ve sutun verilirse rastgele ürün/kategori) için farkların %90 aralığı."""
    rng = np.random.default_rng(tohum)
    bas, bit = m.veri_araligi(veri)
    k = pencere(metrik)
    ilk, son = bas + pd.Timedelta(days=k - 1), bit - pd.Timedelta(days=k + _bekleme(metrik))
    if son <= ilk:
        return None
    degerler = agirlik = None
    if sutun:                       # satır sayısıyla ağırlıklı: tavsiyeler çoğunlukla çok satan ürünlere verilir
        say = m.cerceveler(veri)[m.METRIKLER[metrik].cerceve][sutun].value_counts()
        if say.empty:
            return None
        degerler, agirlik = say.index.to_numpy(), (say / say.sum()).to_numpy()
    farklar = []
    for _ in range(PLASEBO_DENEME):
        t0 = ilk + pd.Timedelta(days=int(rng.integers(0, (son - ilk).days + 1)))
        f = {sutun: [rng.choice(degerler, p=agirlik)]} if sutun else None
        fark, _ = fark_hesapla(veri, metrik, t0, f)
        if not np.isnan(fark):
            farklar.append(fark)
        if len(farklar) == n:
            break
    if len(farklar) < 10:
        return None
    alt, ust = np.quantile(farklar, BAND)
    return {"alt": float(alt), "ust": float(ust), "medyan": float(np.median(farklar)), "n": len(farklar)}


def karar(metrik, fark, band):
    if fark is None or np.isnan(fark):
        return "yetersiz_veri"
    if band is None or band["alt"] <= fark <= band["ust"]:
        return "belirsiz"
    return "olumlu" if fark * m.METRIKLER[metrik].iyi_yon > 0 else "olumsuz"


def olc(veri, kayit, bantlar=None):
    """Tek bir kaydın ölçümü (sözlük). bantlar: aynı çalışmada plasebo bantlarını paylaşmak için önbellek."""
    bantlar = {} if bantlar is None else bantlar
    metrik = izlenen_metrik(kayit["tur"])
    t0 = pd.Timestamp(kayit["uygulama_tarihi"])
    f = kontrol_filtresi(kayit.get("ilgili"), metrik)
    n = pencere(metrik)
    bit = m.veri_araligi(veri)[1]
    hazir_tarih = t0 + pd.Timedelta(days=n + _bekleme(metrik))
    tl_tarih = t0 + pd.Timedelta(days=VARSAYILAN_PENCERE + _bekleme("katki_payi"))
    s = {"id": kayit["id"], "tur": kayit["tur"], "baslik": kayit["baslik"], "uygulama_tarihi": kayit["uygulama_tarihi"],
         "metrik": metrik, "metrik_baslik": m.METRIKLER[metrik].baslik, "birim": m.METRIKLER[metrik].birim,
         "goreli": m.METRIKLER[metrik].birim in GORELI, "pencere_gun": n,
         "kontrol": "mağazanın geri kalanı" if f else "yok (mağaza geneli)",
         "olculebilir_tarih": str(hazir_tarih.date()), "beklenen_tl": kayit.get("beklenen_tl"),
         "once": None, "sonra": None, "degisim": None, "kontrol_degisim": None, "fark": None,
         "band_alt": None, "band_ust": None, "gerceklesen_tl": None}
    if hazir_tarih > bit:
        return {**s, "durum": "bekliyor"}
    fark, ayrinti = fark_hesapla(veri, metrik, t0, f, n)
    anahtar = (metrik, next(iter(f)) if f else None)
    if anahtar not in bantlar:
        bantlar[anahtar] = plasebo_bandi(veri, metrik, anahtar[1])
    band = bantlar[anahtar]
    s.update({k: _sayi(v) for k, v in ayrinti.items()})
    s.update({"fark": _sayi(fark), "band_alt": band and band["alt"], "band_ust": band and band["ust"],
              "durum": karar(metrik, fark, band)})
    if tl_tarih <= bit:
        s["gerceklesen_tl"] = _sayi(gerceklesen_tl(veri, t0, kontrol_filtresi(kayit.get("ilgili"), "katki_payi")))
    return s


def _sayi(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else float(x)


def rapor(veri, kayit_listesi=None):
    """Tüm kayıtların ölçümü, uygulama tarihine göre yeniden eskiye."""
    liste = list(kayitlar(veri).values()) if kayit_listesi is None else kayit_listesi
    bantlar = {}
    return sorted([olc(veri, k, bantlar) for k in liste], key=lambda s: s["uygulama_tarihi"], reverse=True)


def kaydet_rapor(veri):
    sonuc = rapor(veri)
    yol = CIKTILAR / veri / "etki_takibi.json"
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps({"veri": veri, "zaman": datetime.now().isoformat(timespec="seconds"),
                               "olcumler": sonuc}, ensure_ascii=False, indent=2), encoding="utf-8")
    return sonuc


def deneme_kayitlari(veri, tarih):
    """Bugünkü aksiyon planını verilen tarihte uygulanmış sayar (kaydetmez): yöntemi geçmiş veride göstermek için."""
    from tavsiye import motor
    liste, _, _ = motor.tavsiyeler(veri)
    return [kayit_olustur(x, tarih) for x in motor.aksiyon_plani(liste)["aksiyonlar"]]


# ====================================================
# 4) KOMUT SATIRI
# ====================================================

DURUM_ADI = {"olumlu": "✓ olumlu", "olumsuz": "✗ olumsuz", "belirsiz": "~ belirsiz", "bekliyor": "… bekliyor",
             "yetersiz_veri": "? yetersiz veri"}


def _bicim(s, alan):
    x = s[alan]
    if x is None:
        return "—"
    if s["goreli"]:
        return f"{x * 100:+.1f}%"
    return f"{x * 100:+.1f} puan" if s["birim"] == "oran" else f"{x:+.2f}"


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--veri", default="sahte", choices=["sahte", "gercek"])
    p.add_argument("--deneme", help="YYYY-AA-GG: bugünkü planı bu tarihte uygulanmış say (kaydetmez)")
    a = p.parse_args()
    olcumler = rapor(a.veri, deneme_kayitlari(a.veri, a.deneme)) if a.deneme else kaydet_rapor(a.veri)
    if not olcumler:
        print("Kayıtlı uygulama yok: Aksiyon Planı'nda 'yapıldı' işaretleyin veya --deneme kullanın.")
    for s in olcumler:
        tl_ = "—" if s["gerceklesen_tl"] is None else f"{s['gerceklesen_tl']:,.0f}"
        bek = "—" if s["beklenen_tl"] is None else f"{s['beklenen_tl']:,.0f}"
        print(f"{DURUM_ADI[s['durum']]:16s} {s['baslik'][:60]}\n"
              f"    {s['metrik_baslik']}: fark {_bicim(s, 'fark')} (bant {_bicim(s, 'band_alt')} … "
              f"{_bicim(s, 'band_ust')}), kontrol: {s['kontrol']} · TL/ay beklenen {bek}, gerçekleşen {tl_}"
              + (f" · ölçülebilir: {s['olculebilir_tarih']}" if s["durum"] == "bekliyor" else ""))
