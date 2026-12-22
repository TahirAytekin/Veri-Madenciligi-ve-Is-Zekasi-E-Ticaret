# Sunum: 5 Dakikalık Panel Demosu (F6-03)

Final sunumda paneli canlı gezdirecek kişi için hazırlanmış senaryo: hangi sayfada neye tıklanacak, ne
söylenecek, jüri ne sorabilir. Kılavuzun yerine geçmez; sayfaların ayrıntılı anlatımı kullanım kılavuzundadır
(F6-04).

**Kural:** Sunumda yalnızca **sahte veri** gösterilir (ekranda gerçek mağaza rakamı olmasın). Gerçek veride
elde edilen sonuçlar konuşurken söylenebilir; hepsi [DURUM.md](../DURUM.md) ve
[02_dogrulama.md](02_dogrulama.md) içinde yazılıdır.

---

## Sunumdan önce (10 dakika)

- [ ] `python calistir.py --veri sahte` çalıştı; sol menüde "Son güncelleme" görünüyor, sayfalarda "Bazı model
      çıktıları yok" uyarısı yok.
- [ ] `python -m streamlit run web/app.py`; sol menüde **Veri: sahte** seçili.
- [ ] Tarayıcı yakınlaştırması %110–125 (projeksiyonda okunsun); gereksiz sekmeler kapalı.
- [ ] Aksiyon Planı'nda deneme için işaretlenen "yapıldı" kutuları temizlendi.
- [ ] **Yedek:** internet demosunun bağlantısı ayrı sekmede açık (yerel panel açılmazsa oradan devam edilir).
      O da yoksa her sayfanın ekran görüntüsü bir klasörde hazır.
- [ ] Asistan gösterilecekse: `.env`'de anahtar var ve bir soru önceden denendi (ilk soru yavaş olabilir).

---

## Akış

Toplam ~5 dakika. Her adımda **tek mesaj**; ayrıntıya jüri sorarsa girilir.

### 1. Genel Bakış (45 sn)
**Yap:** sayfayı açık bırakın; sağlık skorunu ve en düşük bileşeni gösterin, "En önemli 5 uyarı"dan birini açın.

**Söyle:** "Satıcı paneli açınca mağazasının son 30 gününü önceki 30 günle karşılaştırılmış olarak görüyor. Sağlık
skoru tek bir sayı ama asıl değeri, sorunun hangi alanda olduğunu göstermesi."

### 2. Aksiyon Planı (1 dk)
**Yap:** ilk aksiyonun **"Kanıt ve hesap"** kutusunu açın; aylık TL etkisini ve güveni gösterin.

**Söyle:** "Sistem yalnızca 'şunu yap' demiyor: her tavsiyenin kanıtı, aylık TL etkisi ve güven düzeyi var. Güven,
o tavsiyenin dayandığı yöntemin gerçek veride doğrulanıp doğrulanmadığına bağlı."

### 3. İade ve Beden (1 dk)
**Yap:** sayfanın altındaki **Beden önerici**'ye boy **165**, kilo **58** girin → öneri **M**. Sonra ürün olarak
kalıp tablosunda **dar** görünen, beden iadesi en çok olan ürünü seçin → öneri **L**'ye kayar.

**Söyle:** "Kalıbı dar çıkan üründe öneri bir beden büyüyor. Beden önerisi, gerçek veride doğrulanan sonucumuz:
satıcının kendi önerdiği bedenle %45–50 tam, %94–96 bir beden farkla aynı."

### 4. Finans ve Senaryo (1 dk)
**Yap:** "Beden kaynaklı iadeler azalırsa" kaydırıcısını **%50** yapın; "Aylık katkı payı farkı"nı ve yan yana iki
şelaleyi gösterin.

**Söyle:** "Satıcı bir kararın etkisini uygulamadan önce görebiliyor. Beden iadelerini yarıya indirmek ayda bu
kadar katkı payı getiriyor; aynı hesap Aksiyon Planı'ndaki TL etkilerinde de kullanılıyor."

### 5. Model Doğrulama (1 dk)
**Yap:** model − referans farkı grafiğini gösterin (yeşil ve gri noktalar).

**Söyle:** "Modelleri sahte veriyle eğittik, gerçek mağaza verisiyle test ettik. Eğitimsiz basit yöntemi gerçekte
geçemeyen modelleri saklamadık: panel o durumda daha basit ama daha iyi çalışan yöntemi kullanıyor."

### 6. Asistan (15 sn, isteğe bağlı)
**Yap:** örnek sorulardan **"Bu hafta ilk ne yapmalıyım?"**a basın; cevabın altındaki **Kullanılan araçlar**'ı açın.

**Söyle:** "Asistan sayıları kendisi uydurmuyor; her sayı bir araçla hesaplanıyor ve hangi araçla hesaplandığı
görünüyor."

**Kapanış (10 sn):** "Sistem Trendyol'a hiçbir şey yazmıyor; yalnızca okuyor ve öneriyor. Kararı satıcı veriyor."

---

## Jürinin sorabileceği sorular

| soru | kısa cevap | kaynak |
|---|---|---|
| Neden modeller gerçek veriyle eğitilmedi? | Gerçek veri yalnızca son 3 ay; tamamı dürüst bir test için ayrıldı ve eğitimde, ayar seçiminde, özellik tasarımında hiç kullanılmadı. Sahte verinin "gizli doğru cevabı" bilindiği için yöntemin doğruluğu ayrıca orada kontrol edildi (iki seviyeli doğrulama). | [MODEL_DOGRULAMA.md](../MODEL_DOGRULAMA.md) |
| Modellerin çoğu referansı geçememiş, bu başarısızlık değil mi? | Hayır, ölçülmüş bir bulgu. Başarı ölçütü eğitimden önce yazıldı; geçemeyen modelin yerine panelde daha iyi çalışan basit yöntem kullanılıyor. Gerçekte doğrulanan iki sonuç (beden önerisi, soru cevap önerici) panelde kullanılıyor. | [02_dogrulama.md](02_dogrulama.md) |
| Sahte veri gerçeğe ne kadar benziyor? | Sahte veri, test döneminden önceki gerçek veriye kalibre edildi; iade yapısı hedeflerinin 15/16'sı tutuyor. | [sahte_v2_kalibrasyon.md](sahte_v2_kalibrasyon.md) |
| Müşterilerin kişisel verileri ne oluyor? | Analizde kullanılmayan kişisel veriler diske hiç yazılmıyor; müşteri ID'si tek yönlü özetleniyor; gerçek veri GitHub'da yok ve panel yalnızca yerel bilgisayarda açılıyor. | README → Kişisel veriler (KVKK) |
| TL etkileri ne kadar güvenilir? | Üst sınırdır, ürün maliyeti hariçtir ve aksiyonların etkileri kısmen örtüşür; her tavsiyede varsayımlar açıkça yazıyor. | [TAVSIYE_KURALLARI.md](../TAVSIYE_KURALLARI.md) |
| Asistanın maliyeti ne? | Seçilen model (Haiku) 32 soruluk değerlendirmede %96,9 doğru; soru başına yaklaşık 0,08 sent. | [F4-05 model kartı](../modeller/F4-05.md) |
| İndirim kararında fiyat esnekliğini nasıl ölçtünüz? | Mağaza verisinden ölçülemedi (kuponlar yavaş satan ürünlere veriliyor, ters nedensellik). Panel nedenini gösteriyor ve kontrollü kupon denemesi öneriyor. | [F2-10 model kartı](../modeller/F2-10.md) |

---

## Bir şey ters giderse

| durum | ne yapılır |
|---|---|
| Panel açılmıyor | Yedek sekmedeki internet demosuna geçin; o da yoksa ekran görüntüleriyle devam edin. |
| Sayfada "Bazı model çıktıları yok" uyarısı | Sunumda düzeltmeye çalışmayın; o sayfayı atlayıp sonraki adıma geçin. |
| Asistan yavaş ya da hata veriyor | "Her soru ücretli bir API çağrısı, demoda kapatabiliyoruz" deyip adımı atlayın. |
| Süre azaldı | 3 ve 5. adımlar (beden önerici, model doğrulama) projenin en güçlü iki kanıtı; diğerlerini kısaltın. |
