# Sahte veri v5: 22.12.2026'ya uzatılmış, yeni gerçek özetlere göre

`python hazirlama/sahte_veri_uret.py --v5` → `veri/sahte_v5/` (git'e girmez). v2 (`veri/sahte/`) değişmedi; v5 = v4 fiyat
seviyesi ([rapor](sahte_v4_fiyat.md)) + iki değişiklik:

1. **Veri çekim anı 22.12.2026 16:00** (v2: 16.10.2026). Kasım–Aralık kampanyaları (11.11, Black Friday, Efsane Kasım) ve
   yılbaşı dönemi sahte veride de var. 12 tablonun hepsi bu tarihe kadar dolu (14.787 paket, 1.762 iade talebi,
   38.418 finans hareketi).
2. **Birden fazla ürünlü paket oranı:** sepete ikinci ürün olasılığı 0,075 → 0,035. Gerçekte %3,4 (eski veri, DURUM.md) ve
   %3,8 (yeni pencere); v2/v4'te %7,3.

## Gerçekle karşılaştırma (güvenilir dönem: gerçek 23.11–22.12; sahte son 60 gün)

| | gerçek | v2 | v4 | v5 |
|---|---|---|---|---|
| paket | 576 | 2.036 | 2.037 | 2.093 |
| brüt birim fiyat, medyan | 1.163 | 699 | 799 | 899 |
| ortalama sepet (net) | 1.173 | 842 | 923 | 927 |
| medyan sepet (net) | 1.110 | 652 | 784 | 802 |
| indirim % | 10,5 | 9,4 | 9,7 | 12,8 |
| komisyon % | 20,0 | 20,7 | 20,7 | 20,5 |
| çok ürünlü paket % | 3,8 | 7,3 | 7,3 | 4,1 |
| iptal % | 2,6 | 2,9 | 3,1 | 2,3 |
| teslim medyan (gün) | 2,81 | 2,82 | 2,82 | 2,82 |

Sepet ve fiyat farkı v4'ten beri değişmedi: kalan fark **kategori karışımından** (barkodlu satış olmadan kalibre
edilemez). Çok ürünlü paket oranı tuttu. İndirim v5'te gerçekten 2,3 puan yüksek: sahtenin 60 günlük penceresi
Efsane Kasım ve Black Friday'i içeriyor, gerçek güvenilir penceresi (23.11'den) yalnızca Black Friday'i; bu fark
pencere farkından da olabilir, ayarlanmadı.

## Hâlâ tutmayanlar (bilinçli olarak ayarlanmadı)
- **Haftalık seyir:** gerçek 23.11'den sonra 20 → 46 → 142 → 318 paket/hafta (artış; kısmen çekim kesilmesi olabilir,
  ayrıştırılamıyor). Sahte aynı haftalarda 372 → 232 → 140 → 181 (düşüş).
- **Saat dağılımı** (gece 00–06: gerçek %12, sahte %25) ve **hafta sonu payı** (%34 / %24–27): 7 haftalık örnek, saat
  dilimi belirsiz; kalibre edilmedi.
- **Teslim süresi kuyruğu** (p90 12,6 gün, sahte 4,3): gerçekte uzun gecikmeler var, sahtede yok.
- **Tekrar alan müşteri oranı**, 7 haftalık pencerede ölçülemez.
- **Durum dağılımı:** gerçekte yoldaki (Shipped) paket %24, sahtede %0,3.

## Ne için kullanılır
- Seviye 1 (gizli doğru cevap) testleri ve demo: Kasım–Aralık dönemini de içeren tam 12 tablo.
- **Model eğitiminde kullanılmaz** ve gerçek test sonucu için kanıt sayılmaz ([F2-14](../modeller/F2-14.md)): v5
  yeni gerçek pencerenin toplu özetlerine göre ayarlandı, yani bu pencereye karşı kör değil.
- Eksik tablolar (iade, finans, yorum, soru, kargo faturası) **sahte olarak üretilmiştir**; gerçek veriden gelmez.
