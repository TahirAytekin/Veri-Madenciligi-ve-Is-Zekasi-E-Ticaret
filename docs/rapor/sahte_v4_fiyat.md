# Sahte veri v4: fiyat seviyesi (Kasım–Aralık 2026 gerçek verisine göre)

`python hazirlama/sahte_veri_uret.py --v4` → `veri/sahte_v4/` (git'e girmez). Varsayılan v2 (`veri/sahte/`) değişmedi:
aynı tohumla birebir aynı çıktıyı üretir, rastgele sayı dizisi v4'te de v2 ile aynıdır.

## Neden
05.11–22.12.2026 gerçek verisinde (584 paket) ortalama sepet 1.167 TL; v2 sahte verinin son 60 günü 842 TL.
Medyan brüt birim fiyat 1.141 TL'ye karşı 699 TL.

## Ne değişti
Katalogdaki ürünler adlarından kategoriye ayrıldı; brüt fiyat ≈ net / 0,895 alındı. Yalnızca örneği yeterli (≥20 ürün)
ve 10.–90. yüzdelik aralığı v2 aralığının belirgin dışında kalan iki kategori değişti:

| Kategori | Katalog (n, brüt q10–q90) | v2 aralığı | v4 aralığı |
|---|---|---|---|
| Eşofman Altı | 22 ürün, 578–1.313 | 449–849 | 579–1.299 |
| T-Shirt | 33 ürün, 628–1.519 | 449–799 | 629–1.499 |

Jeans, Alt-Üst Takım, Spor Eşofman Takımı, Şort, Kemer, Bluz ve Body katalogda zaten v2 aralığına uyuyor; değişmedi.
Ceket (5 ürün) ve diğerleri için örnek yetersiz.

## Sonuç (son 60 gün, brüt birim fiyat)

| | Gerçek | v2 | v4 |
|---|---|---|---|
| q10 | 550 | 449 | 449 |
| medyan | 1.141 | 699 | 799 |
| q90 | 1.999 | 1.549 | 1.549 |
| ortalama | 1.236 | 853 | 938 |
| ortalama sepet (net) | 1.167 | 842 | 923 |
| medyan sepet (net) | 1.092 | 652 | 784 |
| indirim % | 10,5 | 9,4 | 9,7 |

Fark yaklaşık üçte bir kapandı. Kalan fark **kategori karışımından** geliyor: gerçekte pahalı kategoriler (jeans, takım)
satışın daha büyük payını alıyor, ucuz kategoriler (kemer, eşofman altı) daha küçük. Gerçek satış satırlarında barkod
olmadığı için satış karışımı ölçülemiyor; `KATEGORILER` içindeki göreli talep ağırlıkları bu veriyle kalibre edilemez.

## Sınırlar
- Katalogdaki `satis_fiyati`, bir satıştaki net fiyatın kopyası; liste fiyatı değil.
- Kalan fark için barkodlu 12 tablolu bir çekim gerekir; sonra talep ağırlıkları fiyat dağılımına göre ayarlanabilir.
- Enflasyon geriye doğru uygulandığı için v4'te tüm geçmiş fiyatlar da yukarı kayar.
- v4 modellerle denenmedi; model doğrulaması v2 üzerinde yapıldı.
