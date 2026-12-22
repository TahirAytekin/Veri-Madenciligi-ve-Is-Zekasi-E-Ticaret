# Durum — Kaldığımız Yer

Projeye dönen ya da yeni katılan herkesin ilk okuyacağı sayfa. **Her devirde ve her PR birleştirmesinde güncellenir.**

**Son güncelleme:** 2026-12-22 · **Güncelleyen:** Tahir (Aralık PR'ları birleştirildi; F3-06 düzeltmesi)
**Takvim:** 14 gün, Gün 1 = 26.10.2026 Pzt, teslim = 08.11.2026 Paz ([plan §4](PROJE_PLANI.md#4-takvim-14-gün))
**Bugün:** Gün 1 (26.10) · **Güncel faz:** F2 tamamlandı (P1) → F3 — Tavsiye motoru
**Depo:** https://github.com/TahirAytekin/Veri-Madenciligi-ve-Is-Zekasi-E-Ticaret

---

## Şu an
- Veri altyapısı hazır: gerçek veri (son 3 ay, kişisel veri yok), 2 yıllık sahte veri, analiz tabloları.
- Plan 2 haftaya göre yeniden yazıldı. Yöntem: modeller sahte veriyle eğitilir, gerçek verinin son 3 ayıyla doğrulanır ([MODEL_DOGRULAMA.md](MODEL_DOGRULAMA.md)).
- Depo GitHub'a yüklendi (2026-10-24).
- `main` dalı korumada: silinemez, `--force` push yapılamaz (doğrudan push serbest).
- Ekip depoya eklendi: 4 collaborator (F0-01 ✅).
- Ortam doğrulandı (F0-02 ✅): Python 3.14'te tüm paketler kurulu; hazır modeller indirildi ve Türkçe örneklerle denendi; `python -m pytest` ile 19 kontrol.
- Metrikler hazır (F1-01, F1-02 ✅): 39 metrik, `analiz/metrikler.py`, tanımlar `docs/METRIKLER.md`. İade oranı 21 gün olgunlaşma ve az örnek kuralıyla hesaplanıyor.
- Gerçek veride iki düzeltme: bölünmüş (`UnPacked`) paketler çift sayılmıyor; iadeler pakete satır üzerinden bağlanıyor.
- Durum analizi hazır (F1-03 ✅): `python -m analiz.durum --veri sahte` → sağlık skoru + 11 kuraldan içgörüler (gerçek veride 81/100, 18 içgörü).
- Senaryo simülatörü hazır (F1-05 ✅): değişiklik yokken gerçek katkı payını %1,6 farkla tutturuyor. Gerçek veride beden iadelerini yarıya indirmek aylık +26 bin TL, 1 desi küçültmek yalnızca +0,9 bin TL (Trendyol Express'te 0–2 desi aynı ücret).
- Model altyapısı hazır (F2-01 ✅, F1-04 ✅): `modeller/ortak/` (aktarılabilir özellikler, sızıntısız geçmiş özellikleri, sahte → gerçek değerlendirme). Gerçek–sahte raporu: 4 özellik (`ay`, `saat`, `indirim_orani`, `model_onceki_puan`) gerçekte ters ilişkili, modellerden çıkarıldı. Beden–iade ilişkisi iki veride aynı. Çıta: eğitimsiz referans AUC 0,680.
- İade riski modeli hazır (F2-02 ✅, [model kartı](modeller/F2-02.md)): sahtede referansları geçiyor (AUC 0,691 vs 0,664), gerçekte mağazanın ürün geçmişini geçemiyor (0,671 vs 0,680; fark anlamlı değil). Monotonluk kısıtı gerçek AUC'yi 0,58'den 0,67'ye taşıdı. Karar: ürün düzeyinde risk için ürün geçmişi, beden/sepet eğilimi için model kullanılacak.
- Derin öğrenme iade riski tamamlandı (F2-03 ✅, [model kartı](modeller/F2-03.md)); tasarım ve ölçüt eğitimden önce commitlendi. PyTorch MLP gerçekte 0,669: ürün geçmişini geçemedi, F2-02'den ayırt edilemiyor, sahtede F2-02'den kötü. Web F2-02'yi kullanır. Bulgu: iki model ailesi aynı tavana (~0,68 = ürün geçmişi) çarptı; sahte doğrulama aktarılabilirliği ölçemiyor → karar önerisi K-14.
- **Sahte veri v2 (F1-06 ✅, [rapor](rapor/sahte_v2_kalibrasyon.md)):** sahte üretici test öncesi gerçek veriye (23.10.2025–15.07.2026) kalibre edildi; kalibrasyon hedeflerinin 15/16'sı tutuyor (v1: 6/16). `veri/sahte/` artık v2; v1 `--v1` ile birebir üretilebiliyor. F2-02 gerçekte ortalama 0,626 → 0,665 ve daha kararlı, ama ürün geçmişini (0,680) yine geçemiyor. Düzeltmeler: F2-02'nin v1 sonucu (0,671) şanslı bir tohumdu; beden düzeyinde eğilim önerisi geri çekildi (beden konumu gerçekte iadeyi öngörmüyor). MLP v2'de 0,590'a düştü. `docs/rapor/01_gercek_sahte.md` v1 verisine aittir.
- **Beden uyumu (F2-04 ✅, [model kartı](modeller/F2-04.md)):** `beden_oner(boy, kilo)` gerçek müşterilerin %42–50'sine tam aldığı bedeni öneriyor (en sık beden: %11–28; 3/3 tohumda anlamlı). Kalıp tablosu: gerçekte 7 dar, 1 bol ürün. Kalıp skoru beden iadesinin yönünü gerçekte zayıf ayırıyor (AUC 0,586, sınırda); satır düzeyi yön modeli kalıp skorunu geçemedi.
- **Talep tahmini (F2-05 ✅, [model kartı](modeller/F2-05.md)):** sahteyle eğitilen model gerçekte "geçen haftanın satışı"ndan anlamlı biçimde kötü (WAPE 0,56–0,65'e karşı 0,47; 3/3 tohum). İki tanı: gerçek çok satanlar sahte ölçeğin dışında (ağaç tavanı) ve gerçek talep kalıcı sıçramalar yapıyor, sahte ise ortalamaya dönüyor. Web'de stok tükenme tablosu geçen haftanın satış hızıyla hesaplanıyor (gerçekte 72 aktif ürün, 2'si 4 haftadan kısa sürede tükenecek).
- **Duygu analizi (F2-06 ✅, [model kartı](modeller/F2-06.md)):** hazır Türkçe BERT gerçek yorumlarda AUC 0,910 (ürün yorumlarında 0,924), ama önceden sabitlenen kelime listesinden (0,833) anlamlı biçimde iyi değil (+0,020 [−0,036, +0,076]). Bulgu: BERT genel puandan çok metindeki şikâyeti yakalıyor (4★ yorumların %79'u şikâyetli). Web'de genel duygu puandan, şikâyet işareti ve konu BERT'ten; gerçekte en sık şikâyet beden/kalıp (56) ve kumaş/kalite (47).
- **Doğrulama raporu (F2-12 ✅, [02_dogrulama.md](rapor/02_dogrulama.md)):** tüm modeller tek tabloda; web için `docs/rapor/02_dogrulama.json`. `python -m modeller.dogrulama_raporu --yeniden` tüm modelleri baştan çalıştırıp (~3 dk) aynı sayıları üretiyor. Gerçekte başarılı: F2-04C beden önerisi; diğerleri basit referansları geçemedi. **Faz 2'nin P1 görevleri tamamlandı (K1 ✅, plandan 6 gün önce).**
- **Tavsiye motoru (F3-01…03 ✅, [kurallar](TAVSIYE_KURALLARI.md)):** 14 kural; her tavsiyede kanıt, aksiyon, aylık TL etkisi (senaryo simülatörüyle aynı birim modeli) ve doğrulama raporuna bağlı güven. `python -m tavsiye.motor --veri gercek` → gerçekte 36 tavsiye; haftalık planın ilk 10 aksiyonu aylık ~28,7 bin TL (üst sınır). En büyük kalem: beden önerici (~10,4 bin TL/ay), stok tükenmek üzere olan çok satan jean (~6,9 bin TL/ay).
- **Ürün sağlık kartı (F3-05 ✅):** `python -m tavsiye.urun_karti --veri gercek` → 76 ürün: 53 iyi, 8 dikkat, 15 sorunlu. Bulgu: gerçek stokların çoğu temsili (1000, 999 …): 72 aktif ürünün 64'ünde stok süresi hesaplanamaz. Stok tablosu ve stok tavsiyeleri buna göre düzeltildi.
- **Soru cevap önerici (F3-04 ✅, [kart](modeller/F3-04.md)):** önerilen beden 235 gerçek satıcı cevabında satıcıyla %45–50 tam, %94–96 ±1 beden aynı (en sık beden %19; 3/3 tohumda anlamlı) → gerçekte doğrulanan ikinci sonuç. LLM taslak (Haiku 5.5, cevap başına ≈ 0,02 sent) önerilen bedeni %88 yazdı (ölçüt %90, tutmadı); sonradan eklenen güvenlik kontrolü yanlış bedenli taslağı şablona çeviriyor. **Faz 3 tamamlandı.**
- **Bilgi tabanı ve arama (F4-01, F4-02 ✅, [kart](modeller/F4-02.md)):** 7 kaynaktan parça (sahte 434, gerçek 352). 5 arama yöntemi önceden kayıtlı 30 soruluk testte karşılaştırıldı: seçilen `multilingual-e5-base` (isabet@5 0,90); küçük model başa baş, BM25 hibriti yardım etmedi. Sıralama ve sayı soruları ("en az iade", "bitmek üzere") aramayla bulunamıyor → araçlar gerekli (F4-03).
- **Asistan araçları (F4-03, F4-06 ✅, [ASISTAN.md](ASISTAN.md)):** 9 araç (metrik, SQL, şema, model çıktıları, ürün kartı, tavsiye, senaryo, beden, bilgi arama); strict şemalar + kodda girdi doğrulama. SQL salt okunur: tek SELECT, DuckDB dış erişimi kapalı ve kilitli, 200 satır; 15 yazma/yönetim ve 4 dosya/ağ denemesi testte reddediliyor. Müşteri metinleri "veri" olarak işaretleniyor.
- **Asistan (F4-04, F4-05 ✅, [kart](modeller/F4-05.md)):** Claude araç döngüsü (`asistan/sohbet.py`), 32 soruluk önceden kayıtlı değerlendirme. Haiku 5.5 %96,9 (gerçek ve sahte), Opus 5.5 %100; kaynak gösterme %100; soru başına 0,0008 $ / 0,022 $ → kural gereği **Haiku seçildi** (K-15). Tek "hata" puanlayıcının kaçırdığı doğru bir ret cevabı (G02). Gömülü talimata (G01) hiçbir koşulda uyulmadı. Turun maliyeti 1,44 $. **Faz 4 tamamlandı.**
- **Web paneli, 1. kısım (F5-01…04, F5-10 ✅):** `streamlit run web/app.py` → Genel Bakış, Aksiyon Planı ("yapıldı" işareti, indirme), Ürünler (portföy matrisi, sağlık kartı), Model Doğrulama. Sayfalar hesap yapmaz; analiz/, tavsiye/, ciktilar/ okur. Uygulama yalnızca `localhost`'ta açılır (`.streamlit/config.toml`; gerçek veri ağa açılmaz). Testler: `tests/test_web.py` (AppTest, sahte veri).
- **Web paneli, 2. kısım (F5-05…09 ✅):** İade ve Beden (kalıp tablosu, beden önerici), Talep ve Stok (tükenme tablosu, tedarik süresine göre sipariş), Finans ve Senaryo (katkı şelalesi, 7 kaydırıcılı simülatör, başa baş), Müşteri Sesi (şikâyet konuları, cevap önerici), Asistan (sohbet, kullanılan araçlar, maliyet). Panel 9 sayfa; hepsi iki veride test edildi. Düzeltme: önbellek yenileme anahtarı Streamlit'te yok sayılıyordu (`_s` → `surum`). **Faz 5'in P1 görevleri tamamlandı** (K3: 9/10 sayfa; Müşteriler P2).
- **Üretim hattı (F6-01 ✅):** `python calistir.py` temiz veriden panelin okuduğu tüm çıktıları üretir (~2 dk); `guncelle.py`'nin son adımı oldu, yani günlük güncelleme paneli de günceller. Modeller yeniden eğitilmez, doğrulama raporu dondurulmuş kalır (testle kanıtlı). Panel veri değişince bellekteki önbellekleri temizler ve "son güncelleme" zamanını gösterir.
- **Geliştirme turu (26.10'da başladı, sırayla):** ~~1. üretim hattı~~ ✅ · ~~2. sahte veri v3~~ ✅ (A ✗, talep modeli başa baş) · ~~3. fiyat esnekliği (F2-10)~~ ✅ (ölçülemedi) · ~~4. GitHub Actions~~ ✅ · ~~5. haftalık PDF rapor~~ ✅ · ~~6. asistanın grafik çizmesi~~ ✅ · ~~7. demo yayını~~ ✅ (kod; yayın bekliyor) · ~~8. sepet analizi~~ ⛔ (veri desteklemiyor) · 9. belgeler, kılavuz, sunum. Müşteriler sayfası (F2-09, F5-11) kapsam dışı: gerçek müşterilerin %97'si tek seferlik.
- **Yeni gerçek veri (22.12.2026) ve F2-14 önceden kaydı:** kısmi dışa aktarım (584 paket, 05.11–22.12; iade/finans/yorum/barkod yok) modellerde kullanılmadı; Kasım eksik/yanlı (ilk haftalar yalnız sonradan hareket görmüş paketler), `kargoya_verilis_tarihi` sipariş zamanından sabit 3 saat önce (kullanılamaz), stok hepsinde 0. Sahte v4 (fiyat, F1-08) ve v5 (22.12'ye uzatılmış, F1-09; [rapor](rapor/sahte_v5.md)) üretildi, v2 ana veri olarak kaldı. **Model sonuçları değişmedi (2/9 ✓).** Yeni bağımsız pencerede (24.10'dan) önceden kayıtlı yeniden test [F2-14](modeller/F2-14.md); tam 12 tablolu çekim bekleniyor, `python hazirlama/yeni_pencere_kontrol.py gercek` önkoşulu denetler.
- **Sahte veri v6 (F1-10 ✅, [rapor](rapor/sahte_v6.md)):** `trendyol_kapsamli_analiz.xlsx` (barkodlu satır) ile kategori payı ve fiyat gerçeğe yaklaştırıldı (ort. sepet 842 → 1.041 TL, gerçek 1.173). Aynı ortamda v2 ve v6 ile modeller çalıştırıldı: **gerçek test yapılamadı** (iade/finans/yorum tabloları yok), karar sayısı 2/9. Seviye 1'de F2-05 (2/3 tohumda ort4'ten anlamlı iyi) ve F2-10 (gizli esneklik 3/3 tohumda aralıkta) v6'da çalışıyor, v2'de çalışmıyordu; gerçek mağaza için kanıt değil. **Çekim uyarısı:** dışa aktarımda en erken teslim 11.12.2026, sipariş 05.11'den; çekim son harekete göre kesilmiş, haftalık artış büyük ölçüde bundan.
- **Sahte veri v3 deneyi (F1-07 ✅, [rapor](rapor/sahte_v3_talep.md)):** talep dinamiği hedefleri 7/7 (v2: 1/7), ama F1-06 iade hedefleri 10/16'ya düştü (eşik 14) → önceden kayda göre **v3 ana veri olmadı**, ana sahte veri v2. Talep modeli v3 ile gerçekte WAPE 0,595 → 0,476: naif tahminden 12 puan geride olmaktan başa başa geldi (ölçüt: anlamlı geçmek, tutmadı); mağaza toplamında naiften iyi. Öneri: v3.1 (talep sabit, iade parametreleri yeniden; ayrı önceden kayıt).
- **İndirim esnekliği (F2-10 ✅, [kart](modeller/F2-10.md)):** ölçülemedi. Yöntem yapay panelde doğru, ama sahte veride gizli cevabı (1,7) bulamadı (0,2–0,6; kupon değişimi az, ürün-hafta başına 2,9 satış). Gerçekte kupon esnekliği −7,5: ters nedensellik (kupon yavaş satanlara veriliyor). Önceden kayda göre 1,5 varsayımı ve "düşük" güven kalır; panel nedenini gösterir ve kontrollü kupon denemesi önerir.
- **GitHub Actions (F0-05 ✅):** her PR'da `.github/kontrol.py` (yasaklı yol, anahtar kalıbı, 20 MB üstü; yerelde `.env` değerleri de) → ruff → sahte veriyle hazırlık + testler (`.github/workflows/kontrol.yml`). Temiz klonda denendi: 294 test geçiyor. GitHub'daki ilk çalışmada yeni paket sürümleri (pandas 3.1, numpy 2.5, Streamlit 1.66, torch 2.14) iki testi bozdu; ikisi de testin kendisindeydi (Streamlit'in yol çözümü ve devre dışı düğme), kod yeni sürümlerle çalışıyor. İş akışı görev dallarında da çalışır; düşen testler ve paket sürümleri herkese açık uyarı olarak yazılır. Bulunup düzeltilenler: (1) temiz kurulumda beden önerici modeli eğitilmiyordu (arkadaşların panelinde İade ve Beden, Müşteri Sesi hata verirdi); (2) **müşteri ID tuzu (`MUSTERI_ID_TUZ`) kodda varsayılan değer olarak GitHub'daydı ve `.env`'deki değerle aynıydı** → koddan kaldırıldı; tuzun yenilenmesi önerildi (proje sahibi).
- **Haftalık PDF rapor (F6-05 ✅):** `python -m tavsiye.haftalik_rapor --veri gercek` veya panelde Genel Bakış / Aksiyon Planı → "Haftalık raporu indir". 2 sayfa: son 7 gün (önceki haftayla), 12 haftalık satış, aksiyon planı, uyarılar, stok ve şikâyet, okuma notu. Üretim hattının son adımı (`ciktilar/<veri>/haftalik_rapor_<tarih>.pdf`). Yazı tipi matplotlib'in DejaVu Sans'ı (her işletim sisteminde aynı). Yeni paketler: fpdf2, matplotlib.
- **Asistanın grafik çizmesi (F4-07 ✅):** yeni araç `grafik_ciz` (metrik veya salt okunur SQL → çizgi/çubuk); grafik panelde çizilir, modele yalnızca özet gider; yarım kalan son hafta/ay için uyarı (model bunu cevapta söylüyor). Gerçek denemede soru başına 0,04–0,12 sent. Araç strict değil: API'nin strict şemalarda toplam 24 isteğe bağlı alan sınırı var (yeni test bu sınırı denetliyor). F4-05 değerlendirmesi Haiku ile yeniden çalıştırıldı: değişiklik yok (%96,9, kaynak %100), grafik istenmeyen soruda grafik çizilmedi.
- **İnternet demosu (F5-12, kod hazır; [DEMO.md](DEMO.md)):** yalnızca sahte veri, hafif paketler (`web/requirements.txt`, PyTorch/transformers yok), `DEMO=1` ile asistan ve Claude kapalı; ilk açılışta çıktılar üretilir (~30 sn), yorum analizi sahte sonuçları depoda (`web/demo_ciktilar/`). Temiz ortamda: 9 sayfa hatasız, en yüksek bellek 333 MB. CI'da yeni "İnternet demosu" işi. **Yayına alma Tahir'de** (Streamlit Community Cloud, adımlar DEMO.md).
- **Sepet analizi (F2-11) kapsam dışı:** gerçek 3.138 siparişin yalnızca 107'sinde (%3,4) birden fazla farklı ürün var; en az 5 kez birlikte alınan tek bir ürün çifti var (10 kez, lift 2,6) ve zaten çapraz satış tavsiyesinde. Kategori düzeyinde de birliktelik yok (en sık çiftlerde lift 0,1–0,4: rastlantıdan daha az birlikte alınıyor).
- **Kullanım kılavuzu (F6-04 ✅):** [KULLANIM.md](KULLANIM.md): kurulum (sahte/gerçek, `.env` alanları), 9 sayfanın kullanımı, haftalık akış, güncelleme komutları, sayıları okuma notları, sorun giderme. README'ye bağlandı; `git clone` satırı gerçek depo adresiyle düzeltildi.
- **Tavsiye etki takibi (F3-06 ✅, [kurallar → Etki takibi](TAVSIYE_KURALLARI.md#etki-takibi-f3-06)):** Aksiyon Planı'nda "yapıldı" işaretlenen tavsiye uygulama tarihiyle kaydedilir; 4 hafta sonra (iade oranında 6 hafta + 21 gün) izlenen metrik önce/sonra karşılaştırılır. Ürün tavsiyelerinde fark içinde fark (kontrol: mağazanın geri kalanı), plasebo gürültü bandı (sahtede tüm medyanlar ≈ 0), beklenen ve gerçekleşen TL/ay yan yana. `analiz/metrikler.hesapla` artık `filtre` / `haric` alıyor (tek ürün, ürün hariç mağaza). Sahte veride planı geçmişe uygulanmış sayan denemede (`--deneme 2026-06-01`) aksiyonların çoğu gürültü içinde ya da yetersiz veri, 1–2'si olumsuz (sayılar o anki aksiyon planına göre değişir; 22.12'de 6 / 3 / 1): sahtede tavsiyeler gerçekten uygulanmadığı için beklenen sonuç. Düzeltme (22.12): gerçekleşen TL'de mağazanın mevsim etkisi zarar eden ürünlerde ters yönde düşülüyordu (`abs`); artık ürünün kendi katkısına aynı oranda uygulanıyor.
- **Sipariş listesi (F5-13 ✅):** Talep ve Stok → "Sipariş listesini indir (.csv)": yalnızca önerilen siparişi olan ürünler, önce tükenecek olan başta; seçilen tedarik süresi ve hedef hafta dosya adında. Excel için BOM'lu UTF-8.
- **Stok ve iade uyarıları (F3-07 ✅):** `python -m tavsiye.uyari --veri sahte`; üretim hattının ve internet demosunun adımı, Genel Bakış'ta 🔔 listesi. E-posta gönderilmez.
- **Ürün segmentasyonu (F2-13 ✅, [kart](modeller/F2-13.md)):** son 90 günün net satışına göre ABC (ilk %80 A, sonraki %15 B), son 12 tam haftanın satış düzenine göre XYZ (CV ≤ 0,5 X, ≤ 1 Y); Ürünler sayfasında ABC/XYZ filtreleri ve ürün kartında segmente göre stok takip önerisi (`analiz/abc_xyz.py`).
- **Sunum demo akışı (F6-03 🟨):** [5 dakikalık panel demo akışı](rapor/sunum_demo_akisi.md) hazır; slaytlar bekliyor.
- **Sıradaki adım:** demoyu yayına al (Tahir) → final rapor (F6-02) ve sunum slaytları (F6-03). Ekip K-14'ü onaylamalı.

## Aktif görevler

Görev üstlenen kişi bir satır ekler, bırakınca siler.

| görev | kim | dal | başladı | son durum (tek cümle) |
|---|---|---|---|---|
| — | | | | |

## Gün 1–3 için sıradaki görevler
1. ~~F0-01: GitHub'a push, collaborator'lar~~ ✅
2. ~~F0-02: paket kurulumları~~ ✅
3. ~~F0-03: Anthropic API anahtarı~~ ✅ (26.10, test isteği başarılı)
4. **F0-04:** herkes kurulumu yapar, "Ekip" tablosuna kendini ekler
5. ~~F1-01 → F1-02: metrik sözlüğü ve `analiz/metrikler.py`~~ ✅
6. ~~F1-03, F1-04, F1-05~~ ✅ · Faz 1 tamamlandı
7. **F5-01:** web iskeleti (artık başlayabilir: metrikler hazır)
8. ~~F2-01 model altyapısı~~ ✅ · ~~F2-02 iade riski (GBM)~~ ✅ · ~~F2-03 iade riski (MLP)~~ ✅ · ~~F1-06 sahte veri v2~~ ✅ · ~~F2-04 beden uyumu~~ ✅ · ~~F2-05 talep~~ ✅ · ~~F2-06 BERT duygu~~ ✅ · ~~F2-12 doğrulama raporu~~ ✅ · ~~F3-01…03 tavsiye motoru~~ ✅ · ~~F3-05 ürün kartı~~ ✅ · ~~F3-04 cevap önerici~~ ✅ · ~~F4-01/02 bilgi tabanı ve arama~~ ✅ · ~~F4-03/06 araçlar ve güvenlik~~ ✅ · ~~F4-04/05 sohbet ve değerlendirme~~ ✅ · **F5:** web

## Ara kontroller
| kontrol | gün | ölçüt | durum |
|---|---|---|---|
| K1 | Gün 7 (01.11) | P1 modelleri gerçek veride test edildi, doğrulama tablosu hazır | ✅ 26.10 |
| K2 | Gün 10 (04.11) | tavsiyeler, aksiyon planı ve asistan çalışıyor | ⬜ |
| K3 | Gün 12 (06.11) | 10 web sayfası çalışıyor | 🟨 26.10: 9 P1 sayfası çalışıyor; 10. sayfa (Müşteriler, F5-11, P2) yok |
| K4 | Gün 14 (08.11) | teslim: rapor, sunum, demo | ⬜ |

## Devredilebilir görevler
Yarım bırakılıp devralınmayı bekleyen görevler (devir notu bağlantısıyla).

| görev | bırakan | devir notu |
|---|---|---|
| — | | |

## Engeller ve açık sorular
- ~~Anthropic API anahtarı (F0-03)~~ ✅ 26.10: `.env` → `ANTHROPIC_API_KEY` (yalnızca proje sahibinde). Bütçe takibi: tahmini toplam ~20–30 $; F4-05'te ölçülecek. Anahtarı olmayan ekip üyeleri asistanın araç ve arama kısmını anahtarsız geliştirebilir.
- **Ürün maliyeti (isteğe bağlı, F1-05):** Senaryo simülatörü maliyetsiz de çalışır; satıcı `barkod, birim_maliyet` listesi verirse gerçek kâr hesaplanır.

## Ekip
| isim | GitHub | iz (plan §6) | kurulum (F0-04) |
|---|---|---|---|
| Tahir | [TahirAytekin](https://github.com/TahirAytekin) | proje sahibi, gerçek veri | ✅ |
| — | [cgnarsln-arch](https://github.com/cgnarsln-arch) | — | ⬜ |
| Deha Furkan Sarıer | [dehasarier2005](https://github.com/dehasarier2005) | F3-06, F5-13, F6-04 | ⬜ |
| Selim | [selimmoroglu](https://github.com/selimmoroglu) | F2-13 | ⬜ |
| Yakup | [yakup-ayata](https://github.com/yakup-ayata) | F3-07 | ⬜ |
| İbrahim Altıparmak | [ibrahimaltiparmak7](https://github.com/ibrahimaltiparmak7) | F6-03 | ⬜ |

## Son devir notları
- 2026-12-19 — Selim — [F2-13 son kontrol ve kullanım kılavuzu](modeller/F2-13.md)
- 2026-12-19 — Selim — [F2-13 Ürünler ekranı ve stok önerileri](devir/2026-12-19-selim-F2-13.md)
- 2026-12-18 — Selim — [F2-13 ürünlerin gelir payı ve haftalık satış düzeni](devir/2026-12-18-selim-F2-13.md)
- 2026-10-24 — Tahir — [Başlangıç: veri altyapısı ve proje planı](devir/2026-10-24-tahir-baslangic.md)

## Ölçümler
| ölçüm | değer | tarih |
|---|---|---|
| Gerçek veri: sipariş paketi | 3.266 (16.07–23.10.2026) | 2026-10-24 |
| Gerçek veri: iade talebi / finans hareketi | 6.350 / 65.055 | 2026-10-24 |
| Asistan: soru başı maliyet | ölçülmedi (F4-05) | — |
