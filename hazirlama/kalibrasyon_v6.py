"""Sahte v6 kategori ağırlıklarını gerçek satış karışımına yinelemeli ayarlar (hazirlama/v6_kalibrasyon.json).

    python hazirlama/kalibrasyon_v6.py            # üretir, son 60 gündeki adet payını ölçer, 'talep' ağırlıklarını günceller

Hedef (`hedef_adet_payi`) gerçek barkodlu satışlardan (05.11–22.12.2026) alınmış toplu yüzdelerdir; kişisel veri içermez.
Gerçek veriye yalnızca bu toplu sayılar girer; model eğitimine gerçek veri girmez.
"""
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

PROJE = Path(__file__).resolve().parents[1]
JSON = Path(__file__).with_name("v6_kalibrasyon.json")
CIKTI = PROJE / "veri" / "sahte_v6"
GUN = 60
TOLERANS = 1.5       # yüzde puanı; hedefi ≥ %3 olan kategorilerde en büyük sapma
EN_COK_TUR = 8


def olc():
    s = pd.read_csv(CIKTI / "siparisler.csv", encoding="utf-8-sig", parse_dates=["siparis_tarihi"])
    sat = pd.read_csv(CIKTI / "siparis_satirlari.csv", encoding="utf-8-sig")
    u = pd.read_csv(CIKTI / "urunler.csv", encoding="utf-8-sig").drop_duplicates("barkod").set_index("barkod").kategori
    son = s[s.siparis_tarihi >= s.siparis_tarihi.max() - pd.Timedelta(days=GUN)]
    sat = sat[sat.paket_id.isin(son.paket_id)].assign(kategori=lambda x: x.barkod.map(u))
    pay = sat.groupby("kategori").adet.sum()
    return 100 * pay / pay.sum()


def ana():
    sys.stdout.reconfigure(encoding="utf-8")
    for tur in range(1, EN_COK_TUR + 1):
        subprocess.run([sys.executable, str(PROJE / "hazirlama" / "sahte_veri_uret.py"), "--v6"], check=True,
                       capture_output=True)
        k = json.loads(JSON.read_text(encoding="utf-8"))
        gozlenen = olc()
        fark = {a: gozlenen.get(a, 0.0) - h for a, h in k["hedef_adet_payi"].items()}
        buyuk = max(abs(f) for a, f in fark.items() if k["hedef_adet_payi"][a] >= 3)
        print(f"tur {tur}: en büyük sapma (hedef ≥%3) {buyuk:.2f} puan")
        if buyuk <= TOLERANS:
            break
        for a, h in k["hedef_adet_payi"].items():
            oran = h / max(gozlenen.get(a, 0.0), 0.1)
            k["talep"][a] = round(k["talep"][a] * min(max(oran, 0.33), 3.0) ** 0.8, 2)
        JSON.write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")
    print(pd.DataFrame({"hedef %": pd.Series(k["hedef_adet_payi"]), "v6 %": gozlenen}).round(1).sort_values("hedef %", ascending=False))


if __name__ == "__main__":
    ana()
