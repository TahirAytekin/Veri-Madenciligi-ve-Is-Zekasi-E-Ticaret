"""Stok ve iade uyarıları (F3-07): mevcut iki kuralın sonucu, yeni çıkanlar işaretli. E-posta gönderilmez.

    python -m tavsiye.uyari --veri sahte

Çıktı: ciktilar/<veri>/uyarilar.json. "yeni": uyarı ilk kez bu veri gününde görüldü (aynı veriyle tekrar
çalıştırmak işareti silmez; kaybolup geri gelen uyarı yeniden yenidir).
"""
import argparse
import json

from analiz import metrikler as m
from modeller.ortak.degerlendir import CIKTILAR
from tavsiye.kurallar import Baglam, iade_artisi, stok_tukenme

KURALLAR = (stok_tukenme, iade_artisi)


def oku(veri):
    try:
        return json.loads((CIKTILAR / veri / "uyarilar.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def calistir(veri="sahte"):
    b = Baglam(veri)
    gun = str(m.veri_araligi(veri)[1].date())
    onceki = {u["id"]: u["ilk_gorulme"] for u in oku(veri)}
    liste = [{"id": t.id, "baslik": t.baslik, "aksiyon": t.aksiyon, "ilk_gorulme": onceki.get(t.id, gun),
              "yeni": onceki.get(t.id, gun) == gun}
             for kural in KURALLAR for t in kural(b)]
    liste.sort(key=lambda u: not u["yeni"])
    (CIKTILAR / veri).mkdir(parents=True, exist_ok=True)
    (CIKTILAR / veri / "uyarilar.json").write_text(json.dumps(liste, ensure_ascii=False, indent=2), encoding="utf-8")
    return liste


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--veri", default="sahte", choices=["sahte", "gercek"])
    liste = calistir(p.parse_args().veri)
    print(f"{len(liste)} uyarı, {sum(u['yeni'] for u in liste)} yeni")
    for u in liste:
        print(f"{'YENİ ' if u['yeni'] else '     '}{u['baslik']}\n      → {u['aksiyon']}")
