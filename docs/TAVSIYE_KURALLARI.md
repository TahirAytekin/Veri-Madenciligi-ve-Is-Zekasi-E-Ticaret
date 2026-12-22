# Tavsiye kuralları (F3-01…03)

Tavsiye motoru, analizleri ve model çıktılarını satıcı için **somut aksiyona** çevirir. Her tavsiye şunları taşır:
- ne görüldü (sayılarla),
- ne yapılmalı,
- ayda kaç TL kazandırır ve bu nasıl hesaplandı,
- ne kadar güvenilir.

**Kod:**
- `tavsiye/sema.py`: tavsiye yapısı.
- `tavsiye/kurallar.py`: kurallar, eşikler (`ESIK`) ve varsayımlar (`VARSAYIM`).
- `tavsiye/motor.py`: önceliklendirme ve plan.

```bash
python -m tavsiye.motor --veri sahte     # → ciktilar/sahte/tavsiyeler.json, aksiyon_plani.json
```

Model çıktısına dayanan kurallar (kalıp, stok, şikâyet) için önce ilgili model çalıştırılmış olmalı. Çıktı yoksa o kural boş döner.

## Beklenen etki nasıl hesaplanır?
**Birim:** aylık katkı payı farkı (TL), ürün maliyeti hariç. Formül, senaryo simülatörüyle (`analiz/senaryo.py`) aynı birim modeli:

```
birim katkı      u = (1 − r) × P × (1 − k) − c − r × ik
önlenen bir iade = P × (1 − k) + ik
```

| sembol | anlam |
|---|---|
| P | birim net fiyat |
| r | iade oranı |
| k | komisyon oranı |
| c | birim kargo + platform bedeli |
| ik | iade başına kargo |

Ürün değerleri son 90 günden alınır. Fiyat değişikliklerinde satış adedi (1 + fiyat değişimi)^(−esneklik) katına çıkar.

**Varsayımlar** (her tavsiyede gösterilir; `VARSAYIM`):

| varsayım | değer | nerede |
|---|---|---|
| kalıp notu, o ürünün beden iadelerini azaltır | %30 | kalıp uyarısı |
| beden önerici, mağazanın beden iadelerini azaltır | %20 | beden önerici |
| iyileştirmeyle mağaza ortalamasına farkın kapanan kısmı | %50 | yüksek iade riski |
| fiyat esnekliği | 1,5 | indirim, kampanya |
| tedarik süresi / stok hedefi | 3 / 6 hafta | stok tükenme |
| kampanya kuponu | %10 | kampanya fırsatı |

## Güven
Güven, tavsiyenin dayandığı bilginin **gerçek veride ne kadar doğrulandığına** bağlıdır ([02_dogrulama.md](rapor/02_dogrulama.md)):
- **yüksek:** mağazanın gözlenen verisi (zarar, cevap süresi) veya gerçekte en güçlü gösterge (ürün geçmiş iade oranı).
- **orta:** gerçekte doğrulanmış model ama varsayımlı etki (beden önerici), sınırdaki model (kalıp skoru), satış hızı tahmini (stok).
- **düşük:** ölçülmemiş varsayıma dayanan etki (fiyat esnekliği), kısa müşteri geçmişi.

Güven puanı: yüksek 0,9 · orta 0,6 · düşük 0,3.

## Kurallar
| kural | ne zaman | aksiyon | etki (TL/ay) | güven |
|---|---|---|---|---|
| `stok_tukenme` | stok < 3 hafta, satış ≥ 1/hafta (F2-05 stok tablosu) | X adet sipariş (tedarik + 6 hafta) | 4 haftada kaçacak adet × birim katkı | orta |
| `kalip_uyarisi` | F2-04 kalıp etiketi dar/bol (≥5 beden iadesi) | "bir beden büyük/küçük alın" notu + beden tablosu | aylık beden iadesi × %30 × önlenen iade değeri | orta |
| `beden_onerici` | beden kaynaklı iade payı ≥ %40 | beden önericiyi açıklamalara ve cevaplara ekle | senaryo: beden iadeleri %20 azalırsa | orta (model ✓, etki varsayım) |
| `yuksek_iade_riski` | ürün iade oranı ≥ mağazanın 1,5 katı (≥30 teslim) | beden ağırlıklıysa beden tablosu, değilse açıklama/fotoğraf/kalite | farkın %50'si kapanırsa | yüksek |
| `zarar_eden_urun` | 90 günlük katkı payı < 0 (≥10 adet) | fiyatı başa baş kadar artır / indirimden çıkar / kaldır | zararın durması | yüksek |
| `iade_artisi` | son 30 gün iade oranı ≥ önceki 60 günün 1,5 katı ve +5 puan (≥30 teslim) | son partiyi kontrol et | oran önceki düzeye dönerse | orta |
| `sikayetli_urun` | ≥3 yorum ve şikâyetli yorum ≥ %50 veya puan < 3,5 (F2-06) | en sık şikâyet konusuna göre aksiyon | ölçülmedi | orta |
| `marji_yiyen_indirim` | indirim ≥ %20 ve katkı marjı < %10 (≥10 adet) | indirimi yarıya indir | esneklik 1,5 ile | düşük |
| `kampanya_firsati` | marj ≥ %30, indirim < %5, stok ≥ 8 hafta, şikâyetsiz | %10 kupon | esneklik 1,5 ile (yalnızca pozitifse) | düşük |
| `geciken_cevap` | son 30 gün medyan cevap > 6 saat veya cevapsız > %10 | günde iki kez cevap; cevap önerici | ölçülmedi | yüksek |
| `kargo_desisi` | 1 desi küçültme ≥ 1.000 TL/ay | daha küçük paket | senaryo: desi −1 | orta |
| `capraz_satis` | ≥5 ortak sepet ve lift ≥ 2 (en fazla 3 çift) | "birlikte al" kombini / çapraz kupon | ölçülmedi | orta |
| `sezon_hazirligi` | geçen yıl önümüzdeki 6 hafta ≥ yıllık ortalamanın 1,3 katı (≥20 adet) | stok ve yeni ürün hazırla | ölçülmedi | orta |
| `kayip_musteri` | ≥2 sipariş vermiş müşterilerden ≥10'u 45 gündür gelmedi | takipçiye özel kupon | ölçülmedi | düşük |

## Haftalık aksiyon planı
- **Ölçülebilenler:** öncelik = aylık etki × güven puanı. İlk 7 tanesi plana girer.
- **Ölçülemeyenler:** önem, sonra güven sırasıyla. İlk 3 tanesi plana girer.
- **Toplam kazanç üst sınırdır:** bazı etkiler örtüşür; örneğin kalıp notu ve beden önerici aynı beden iadelerini azaltır.

## Ürün sağlık kartı (F3-05)
`python -m tavsiye.urun_karti --veri gercek` → `ciktilar/<veri>/urun_kartlari.json`. Tek ürün için: `--model <model_kodu>`.

Her kartta şu bölümler var:
- satış: 30 / 90 gün, son 30 günün önceki 30 güne göre değişimi, son 12 haftanın adetleri,
- katkı payı ve birim katkı,
- iade oranı ve beden payı,
- kalıp (F2-04),
- müşteri sesi (F2-06),
- stok (F2-05),
- o ürüne ait tavsiyeler.

Birim ekonomisi tavsiye motoruyla aynıdır.

**Etiketler ve genel durum:**

| durum | etiketler |
|---|---|
| sorunlu | `zarar` · `yuksek_iade` (mağazanın 1,5 katı) · `sikayetli` · `stok_kritik` (1 haftadan kısa, haftada ≥ 1 satış) |
| dikkat | `kalip_dar` / `kalip_bol` · `satis_dusuyor` (≥ %30) · `olu_stok` (stok var, 4 haftadır satış yok) · `stok_az` (3 haftadan kısa) · `iade_artisi` |
| bilgi | `satis_artiyor` (genel durumu etkilemez) |

**Temsili stok:** Gerçek varyantların çoğunun stoğu sembolik (1000, 999 …). Varyant stoğu ≥ 900 olan bir üründe stok süresi hesaplanmaz; stok etiketi ve stok tavsiyesi üretilmez.

## Etki takibi (F3-06)
Bir tavsiye işe yaradı mı? Aksiyon Planı'nda **yapıldı** işaretlenen tavsiye, uygulama tarihiyle birlikte kaydedilir
(`ciktilar/<veri>/etki_kayitlari.json`). Uygulama tarihi, işaret anında verinin son günüdür; gerçek veri her gün
güncellendiği için bugüne denk gelir. Kod: `tavsiye/etki_takibi.py`, panel: Aksiyon Planı → "Uygulanan tavsiyelerin
etkisi", üretim hattı adımı `etki` → `ciktilar/<veri>/etki_takibi.json`.

**Ölçüm.** Her tavsiye türü, aksiyonun doğrudan değiştirmesi beklenen bir metriği izler (`IZLENEN`):

| tür | izlenen metrik | | tür | izlenen metrik |
|---|---|---|---|---|
| `stok_tukenme`, `kampanya_firsati`, `sezon_hazirligi` | satılan adet | | `zarar_eden_urun`, `marji_yiyen_indirim`, `kargo_desisi` | katkı marjı |
| `kalip_uyarisi`, `yuksek_iade_riski`, `iade_artisi` | iade oranı | | `sikayetli_urun` | ortalama puan |
| `beden_onerici` | beden kaynaklı iade payı | | `geciken_cevap` | cevap süresi |
| `capraz_satis` | net satış | | `kayip_musteri` | tekrar eden müşteri oranı |

- **Pencere:** uygulamadan önceki ve sonraki 28 gün (iade oranında 42 gün: az örnekte oran hesaplanamaz). İade içeren
  sayılar (iade oranı, katkı) ayrıca 21 gün olgunlaşma bekler; ölçüm o tarihe kadar "bekliyor" görünür.
- **Ürün / kategori tavsiyesi: fark içinde fark.** fark = Δ ürün − Δ mağazanın geri kalanı. Mevsim, kampanya ve
  genel talep değişimi böylece düşülür. Mağaza düzeyindeki tavsiyelerde (beden önerici, cevap süresi …) kontrol
  grubu yoktur; fark = Δ mağaza ve mevsim etkisi içindedir.
- **Δ:** oran, puan ve sürede sonra − önce; adet ve TL'de göreli değişim (sonra / önce − 1).
- **Gürültü bandı (plasebo):** hiçbir şey yapılmamış rastgele tarih ve (ürün tavsiyesinde, satış hacmiyle ağırlıklı)
  rastgele ürünlerde aynı fark 60 kez hesaplanır; farkların %90'ının düştüğü aralık bant olur. Sahte veride bütün
  plasebo dağılımlarının medyanı ≈ 0 (yöntem hiçbir şey yapılmamışken etki uydurmuyor; `tests/test_etki_takibi.py`).
- **Sonuç:** fark bandın dışında ve metriğin iyi yönündeyse **olumlu**, kötü yönündeyse **olumsuz**, bandın içindeyse
  **gürültü içinde**; metrik hesaplanamıyorsa (az örnek) **yetersiz veri**.
- **Gerçekleşen TL/ay:** katkı payının aylık değişimi; ürün tavsiyesinde mağazanın geri kalanındaki göreli değişim
  ürünün kendi katkısına uygulanıp düşülür (zarar eden üründe zarar da aynı oranda büyür). Tavsiyedeki beklenen etkinin (üst sınır) yanında gösterilir.

**Sınırlar.** Bu bir deney değildir: satıcı aynı dönemde başka şeyler de değiştirmiş olabilir, aynı ürüne iki tavsiye
uygulandıysa etkileri ayrılamaz. Gerçek veride ürün başına satış az olduğu için çoğu ürün tavsiyesi "gürültü içinde"
çıkabilir; bu, etkinin olmadığını değil, bu veriyle ölçülemediğini gösterir. Kesin ölçüm için kontrollü deneme
(ör. benzer iki üründen yalnızca birine kupon) gerekir.

Geçmiş veride denemek: `python -m tavsiye.etki_takibi --veri sahte --deneme 2026-06-01` (bugünkü planı o tarihte
uygulanmış sayar, kaydetmez).

## Yeni kural eklemek
1. `tavsiye/kurallar.py` içine `def kural(b): -> list[Tavsiye]` yaz ve `KURALLAR` listesine ekle.
2. Eşikleri `ESIK`'e, varsayımları `VARSAYIM`'a koy. Sayıyı koda gömme.
3. `tests/test_tavsiye.py` sahte veride hatasız çalıştığını ve alanların dolu olduğunu kontrol eder.
4. Bu tabloya bir satır ekle; etki takibinde izlenecek metriği `tavsiye/etki_takibi.py` → `IZLENEN`'e yaz
   (test, her kuralın bir metriği olduğunu kontrol eder).
