"""Yeni gerçek veri penceresi, F2-14 önceden kayıt koşullarını sağlıyor mu? (model çalıştırmadan önce zorunlu)

    python hazirlama/yeni_pencere_kontrol.py gercek_yeni            # veri/gercek_yeni/
    python hazirlama/yeni_pencere_kontrol.py sahte --baslangic 2026-07-16   # betiği sahte veride denemek için

Çıkış kodu 0: tüm koşullar sağlandı. 1: en az biri sağlanmadı; model testi yapılmaz (docs/modeller/F2-14.md).
Yalnızca sayar; veriyi değiştirmez ve dışarı yazmaz.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import TABLOLAR, VERI, hepsini_oku  # noqa: E402

# ====================================================
# F2-14 ESİKLERİ (önceden kayıtlı; veriye bakılarak değiştirilmez)
# ====================================================

PENCERE_BASI = pd.Timestamp("2026-10-24")   # eski test penceresi 23.10.2026'da bitti; örtüşme yok
OLGUNLASMA_GUN = 21                          # analiz.metrikler.OLGUNLASMA_GUN ile aynı
MAKS_ILK_TESLIM_GUN = 10                     # ilk siparişle en erken teslim arası; fazlası "son hareket"e göre kesilmiş çekim
MIN_TAM_HAFTA = 6                            # talep modeli (F2-05) test penceresi; altında "yetersiz veri"
MIN_OLGUN_SATIR = 1000                       # altında iade modelleri "yetersiz veri" (✓/✗ değil)
MIN_BARKOD_DOLU = 0.99                       # siparis_satirlari.barkod dolu oranı
MIN_BARKOD_ESLESME = 0.95                    # barkodun urunler'de bulunma oranı
MIN_KARGO_SIRALI = 0.95                      # kargoya veriliş >= sipariş zamanı oranı (saat dilimi/kopya kontrolü)
MIN_ILK_HAFTA_ORANI = 0.25                   # ilk 14 günün günlük ortalaması / sonrakinin: kesilmiş/yanlı çekim koruması
ZORUNLU_DOLU = ["urunler", "siparisler", "siparis_satirlari", "siparis_durum_gecmisi", "siparis_indirimleri",
                "sorular", "urun_yorumlari", "iadeler", "finans_hareketleri", "kesintiler", "kargo_faturalari"]


def kontrol(t, baslangic=PENCERE_BASI):
    """(ad, sağlandı mı, açıklama) listesi. t: hepsini_oku çıktısı."""
    sonuc = []

    def ekle(ad, tamam, aciklama):
        sonuc.append((ad, bool(tamam), aciklama))

    bos = [a for a in ZORUNLU_DOLU if len(t[a]) == 0]
    ekle("tablolar dolu", not bos, f"boş: {', '.join(bos)}" if bos else f"{len(ZORUNLU_DOLU)} tablo dolu")

    s, sat, u = t["siparisler"], t["siparis_satirlari"], t["urunler"]
    if len(s) == 0:
        return sonuc
    ilk, son = s.siparis_tarihi.min(), s.siparis_tarihi.max()
    ekle("eski pencereyle örtüşme yok", ilk >= baslangic,
         f"ilk sipariş {ilk:%d.%m.%Y}, gereken ≥ {baslangic:%d.%m.%Y}")
    s = s[s.siparis_tarihi >= baslangic]
    sat = sat[sat.paket_id.isin(s.paket_id)]

    gun = s.groupby(s.siparis_tarihi.dt.normalize()).size()
    ilk14 = gun[gun.index < gun.index.min() + pd.Timedelta(days=14)]
    sonrasi = gun[gun.index >= gun.index.min() + pd.Timedelta(days=14)]
    if len(sonrasi) and sonrasi.mean() > 0:
        oran = (ilk14.sum() / 14) / sonrasi.mean()
        ekle("çekim ilk haftalarda kesilmemiş", oran >= MIN_ILK_HAFTA_ORANI,
             f"ilk 14 gün günlük ort / sonrası = {oran:.2f} (≥ {MIN_ILK_HAFTA_ORANI})")
    else:
        ekle("çekim ilk haftalarda kesilmemiş", False, "14 günden kısa veri")

    # Çekim "son hareket" tarihine göre kesilmişse en erken teslim, pencere başından çok sonra çıkar (22.12.2026'da görüldü:
    # siparişler 05.11'den, en erken teslim 11.12'den). Bu durumda yalnızca geç teslim edilenler kalır: yanlı örnek.
    teslim = s.teslim_tarihi.dropna()
    gecikme = (teslim.min() - s.siparis_tarihi.min()).days if len(teslim) else 999
    ekle("çekim teslim tarihine göre kesilmemiş", gecikme <= MAKS_ILK_TESLIM_GUN,
         f"en erken teslim, ilk siparişten {gecikme} gün sonra (≤ {MAKS_ILK_TESLIM_GUN})")

    dolu = sat.barkod.notna().mean() if len(sat) else 0
    ekle("satırlarda barkod var", dolu >= MIN_BARKOD_DOLU, f"dolu oran {dolu:.3f} (≥ {MIN_BARKOD_DOLU})")
    esles = sat.barkod.dropna().isin(u.barkod).mean() if sat.barkod.notna().any() else 0
    ekle("barkod ürün tablosunda", esles >= MIN_BARKOD_ESLESME, f"eşleşme {esles:.3f} (≥ {MIN_BARKOD_ESLESME})")

    g = s.dropna(subset=["kargoya_verilis_tarihi"])
    sirali = (g.kargoya_verilis_tarihi >= g.siparis_tarihi).mean() if len(g) else 0
    ekle("kargo tarihi sipariş sonrası", sirali >= MIN_KARGO_SIRALI, f"sıralı oran {sirali:.3f} (≥ {MIN_KARGO_SIRALI})")

    ekle("stok bilgisi dolu", bool((u.stok.fillna(0) > 0).any()), f"stoğu >0 olan ürün: {int((u.stok.fillna(0) > 0).sum())}")

    hafta = s.siparis_tarihi.dt.to_period("W-SUN").nunique() - 2     # ilk ve son (eksik olabilen) hafta sayılmaz
    ekle("tam hafta sayısı yeterli", hafta >= MIN_TAM_HAFTA, f"{max(hafta, 0)} tam hafta (≥ {MIN_TAM_HAFTA})")

    olgun = s[~s.iptal & s.teslim_tarihi.notna() & (s.teslim_tarihi <= son - pd.Timedelta(days=OLGUNLASMA_GUN))]
    n = int(sat.paket_id.isin(olgun.paket_id).sum())
    ekle("olgun satır sayısı yeterli", n >= MIN_OLGUN_SATIR,
         f"{n} olgun satır (≥ {MIN_OLGUN_SATIR}; altı 'yetersiz veri': model ✓/✗ ilan edilmez)")

    i, f = t["iadeler"], t["finans_hareketleri"]
    i, f = i[i.siparis_tarihi >= baslangic], f[f.siparis_tarihi >= baslangic]   # pencere öncesi siparişlerin kayıtları sayılmaz
    if len(i):
        ekle("iade satırları siparişe bağlı", i.satir_id.dropna().isin(sat.satir_id).mean() >= 0.95,
             f"eşleşme {i.satir_id.dropna().isin(sat.satir_id).mean():.3f}")
    if len(f):
        ekle("finans paketleri siparişe bağlı", f.paket_id.dropna().isin(s.paket_id).mean() >= 0.9,
             f"eşleşme {f.paket_id.dropna().isin(s.paket_id).mean():.3f}")
    return sonuc


def ana(klasor, baslangic=PENCERE_BASI):
    yol = VERI / klasor
    if not (yol / "siparisler.csv").exists():
        print(f"Bulunamadı: {yol}")
        return 1
    eksik = [a for a in TABLOLAR if not (yol / f"{a}.csv").exists()]
    if eksik:
        print(f"Eksik tablo dosyaları: {eksik}")
        return 1
    sonuc = kontrol(hepsini_oku(yol), baslangic)
    for ad, tamam, aciklama in sonuc:
        print(f"{'✓' if tamam else '✗'} {ad}: {aciklama}")
    ok = all(t for _, t, _ in sonuc)
    print("\nSONUÇ:", "koşullar sağlandı: model testine geçilebilir" if ok else "koşullar sağlanmadı: model testi yapılmaz")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    b = PENCERE_BASI
    if "--baslangic" in sys.argv:
        b = pd.Timestamp(sys.argv[sys.argv.index("--baslangic") + 1])
    sys.exit(ana(sys.argv[1], b))
