# Sahte veri v6: gerçek barkodlu satış karışımına göre; modeller v2 ve v6 ile karşılaştırması

`python hazirlama/sahte_veri_uret.py --v6` → `veri/sahte_v6/` (git'e girmez). Ağırlıklar `hazirlama/v6_kalibrasyon.json`,
yinelemeli ayar `hazirlama/kalibrasyon_v6.py`. v2 (`veri/sahte/`) değişmedi. v6 = v5 (22.12.2026'ya uzatma, çok ürünlü paket
%3,7) + **kategori satış payları ve fiyat aralıkları gerçek barkodlu satıştan** (`trendyol_kapsamli_analiz.xlsx`, 611 satır,
616 adet, 05.11–22.12.2026). Gerçek veriden yalnızca toplu yüzdeler ve fiyat yüzdelikleri alındı; satır, müşteri, ürün
adı kopyalanmadı.

## 1. Sahte ne kadar yaklaştı (son 60 gün; gerçek: 05.11–22.12)

| | gerçek | v2 | v5 | v6 |
|---|---|---|---|---|
| medyan brüt birim fiyat (TL) | 1.163 | 699 | 899 | **1.099** |
| ortalama sepet, net (TL) | 1.173 | 842 | 927 | **1.041** |
| medyan sepet, net (TL) | 1.110 | 652 | 802 | **969** |
| brüt fiyat q10 / q90 | 550 / 1.999 | 449 / 1.549 | 449 / 1.699 | 499 / 1.799 |
| çok ürünlü paket % | 3,8 | 7,3 | 4,1 | 3,7 |
| indirim % | 10,5 | 9,4 | 12,8 | 13,3 |
| komisyon % | 20,0 | 20,7 | 20,4 | 20,6 |

Kategori adet payları (hedef → v6): jeans 22,9 → 21,5 · eşofman altı 12,7 → 13,4 · bluz 11,6 → 11,2 · kemer 10,8 → 11,5 ·
t-shirt 8,3 → 6,8 · alt-üst takım 6,9 → 6,3 · spor eşofman takımı 5,8 → 6,0 · pantolon 5,8 → 6,1 · body 5,4 → 5,7 ·
ayakkabı (oxford 4,0 → 4,4, sneaker 1,4 → 1,6). Hedefi %3'ün üstündeki kategorilerde en büyük sapma 1,5 puan.

**Hâlâ tutmayan:** indirim oranı (13,3; gerçek 10,5: sahte kampanya takvimi gerçekten daha cömert), medyan sepet (−%13), fiyat
q10 (499 / 550). Yoldaki paket payı, saat dağılımı, teslim süresi kuyruğu ayarlanmadı ([v5 raporu](sahte_v5.md)).

## 2. Gerçek veri uyarısı: çekim "son hareket"e göre kesilmiş
Kapsamlı dosyada siparişler 05.11.2026'dan, **en erken teslim tarihi ise 11.12.2026'dan** başlıyor. Yani dosyada yalnızca son
~11 günde hareket görmüş paketler var; 11.12'den önce teslim edilen paketler yok. Haftalık "artış" (3 → 20 → 46 → 142 → 318 paket)
büyük ölçüde bundan kaynaklanıyor, mağaza 3 kat büyümüş değil. Güvenilir sipariş penceresi yaklaşık **11–22.12** (son tam
hafta ≈ 45 paket/gün). Kategori payı ve fiyat hedefleri bu yanlı örnekten çıktı: pencerenin çoğunluğu güvenilir günlerden
oluştuğu için etkisi küçük olmalı, ama ölçülemedi. `hazirlama/yeni_pencere_kontrol.py`'ye bu durumu yakalayan bir koşul eklendi
(en erken teslim ilk siparişten ≤ 10 gün sonra); bugünkü dosyada 35 gün çıkıyor ve **reddediliyor**.

## 3. Modeller: v2 ve v6 ile, aynı kod, aynı ortam
İki yalıtılmış kopyada (v2 ve v6; her biri 3 tohum 42/1/2) modeller baştan eğitildi. v2 çalıştırması dondurulmuş rapordaki
Seviye 1 sayılarını yeniden üretti (F2-02 model 0,691, kâhin 0,831), yani ortam uyumlu.

**Önemli sınır:** bu tablo **Seviye 1** (sahte veride gizli doğru cevap). v6 farklı bir sahte dünya, bu yüzden Seviye 1'deki
değişiklik "model iyileşti" demek değil, "bu yöntem bu veride çalışıyor mu" sorusunun cevabıdır. **Gerçek test (Seviye 2)
hiçbir model için yapılamadı:** gerçek dosyada iade, finans, yorum, soru, indirim tabloları ve stok yok, çekim yanlı.
Karar sayısı (F2-12, gerçek test) **2/9 olarak kalıyor.**

| görev | önceki karar (gerçek test, F2-12) | ölçüt (Seviye 1) | v2 | v6 | kâhin / referans |
|---|---|---|---|---|---|
| F2-02 iade riski | ✗ | ROC-AUC model / ürün geçmişi | 0,691 / 0,694 | 0,709 / 0,709 | kâhin 0,831 → 0,813 |
| F2-03 MLP iade | ✗ | ROC-AUC | 0,692 | 0,703 | – |
| F2-04A dar kalıp bulma | ✗ | AUC (3 tohum ort.) | 0,992 | 0,964 | – |
| F2-04B beden iadesi yönü | ✗ | AUC model / kalıp skoru | 0,856 / 0,829 | 0,906 / 0,876 | – |
| F2-04C boy-kilodan beden | ✓ | tam isabet / en sık beden | 0,519 / 0,200 | 0,473 / 0,148 | – |
| F2-05 haftalık talep | ✗ | WAPE model / ort4 / geçen hafta | 0,506 / 0,497 / 0,570 | 0,530 / 0,561 / 0,616 | kâhin 0,424 → 0,414 |
| F2-06 duygu | ✗ | AUC BERT / sözlük | 0,947 / 0,748 | 0,956 / 0,758 | – |
| F2-10 indirim esnekliği | ✗ | ölçülen / gizli doğru esneklik | 0,39 / 1,77 | 1,11 / 1,74 | – |
| F3-04 cevap önerici | ✓ | tam isabet | – | – | gerçek satıcı cevabı gerektirir; ölçülemedi |

**Dikkat çeken iki Seviye 1 değişikliği** (projenin kendi başarı koşuluyla: %95 aralık, en az 2/3 tohum):
- **F2-05 talep:** modelin en iyi referans (ort4) karşısındaki WAPE farkı v6'da tohumlar 42/1/2 için −0,036 [−0,048, −0,022],
  −0,040 [−0,064, −0,018], −0,015 [−0,043, +0,006]: **2/3 tohumda model anlamlı biçimde iyi.** v2'de 0/3 (aralıklar 0'ı içeriyor).
- **F2-10 esneklik:** gizli doğru esneklik v6'da 3/3 tohumda %95 aralığın içinde (ör. 42: 1,54 [0,84; 2,23] doğru 1,75). v2'de
  0/3 tohumda aralıkta (ör. 0,18 [−0,82; 1,03] doğru 1,72). Yani yöntem v6'da gizli cevabı bulabiliyor.

Diğerleri küçük ve karışık değişiklikler: F2-02/F2-03/F2-06 hafif yukarı, F2-04A/F2-04C hafif aşağı. Tek tohumlu ölçümlerde
(F2-02, F2-03, F2-06) fark güven aralığı içinde; yorumlanmadı.

### Bu ne anlama gelir, ne anlama gelmez
- **Gelir:** v6 dünyasında talep ve esneklik yöntemleri çalışıyor; v2'de çalışmıyordu. Olası neden: kategori ağırlıkları ve fiyat
  seviyesi değişince ürün başına satış ve kupon dönemleri daha çok gözlem veriyor. Nedeni ayrıca denenmedi.
- **Gelmez:** gerçek mağazada bu iki modelin iyi olacağı. Gerçek test yapılmadı; v6 yeni pencerenin toplu özetlerine göre
  ayarlandığı için ([F2-14](../modeller/F2-14.md)) bu pencereye karşı kör da değil. Bu iki sonuç F2-12 kararlarını değiştirmez.
- Eğitim v2'de kaldı: gerçek test yeniden yapılırken (F2-14) modeller `veri/sahte` (v2) ile eğitilmeye devam eder.
  v6 ile eğitilmiş modeli gerçekte denemek için yeni bir önceden kayıt gerekir (F2-15).

## 4. Yeni gerçek pencere için eksikler (değişmedi)
`iadeler`, `finans_hareketleri`, `kesintiler`, `kargo_faturalari`, `siparis_indirimleri`, `siparis_durum_gecmisi`, `sorular`,
`urun_yorumlari`; ürün tablosunda `stok`, `satista`, `liste_fiyati`; satırlarda `kdv_orani`; `kargoya_verilis_tarihi` kullanılamaz
(sipariş zamanından sabit 3 saat önce). Ayrıca ham müşteri numarası (`Kaynak_siparisler.musteri_id`) projeye alınmadı; yalnızca
anonim `M…` kimliği kullanıldı.
