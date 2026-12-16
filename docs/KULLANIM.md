# Kullanım Kılavuzu (F6-04)

Satıcı panelini kurmak, açmak ve günlük işte kullanmak için adım adım rehber. Geliştirme kuralları için
[CONTRIBUTING.md](../CONTRIBUTING.md), proje durumu için [DURUM.md](DURUM.md).

**Kim hangi bölümü okumalı?**

| okuyan | bölümler |
|---|---|
| Paneli yalnızca denemek isteyen (hoca, jüri) | [1. İnternet demosu](#1-internet-demosu-kurulumsuz) |
| Ekip üyesi (sahte veri) | [2. Kurulum](#2-kurulum) → [3. Paneli açmak](#3-paneli-açmak) → [4. Sayfalar](#4-sayfalar) |
| Mağaza sahibi (gerçek veri) | hepsi, özellikle [5. Günlük kullanım](#5-günlük-kullanım-gerçek-veri) |

Sistem **yalnızca okur ve önerir**: Trendyol'a fiyat, stok ya da cevap yazmaz. Her öneriyi uygulamak satıcının
kararıdır.

---

## 1. İnternet demosu (kurulumsuz)

Panelin tamamen **sahte bir mağazanın verisiyle** çalışan herkese açık sürümü. Tarayıcıda açılır, kurulum gerekmez.
Asistan bu sürümde kapalıdır (her soru ücretli bir API çağrısı olduğu için); cevap önerici şablonla çalışır.
Yayına alma adımları ve demonun içeriği: [DEMO.md](DEMO.md).

---

## 2. Kurulum

**Gerekenler:** Python 3.14 (doğrulanan sürüm), Git ve paketlere ek olarak ilk kullanımda inen hazır Türkçe
modeller (BERT, embedding; ~1 GB) için disk alanı.

```bash
git clone https://github.com/TahirAytekin/Veri-Madenciligi-ve-Is-Zekasi-E-Ticaret.git
cd Veri-Madenciligi-ve-Is-Zekasi-E-Ticaret
python -m venv .venv
.venv\Scripts\activate                      # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python guncelle.py --sahte                  # sahte veri: analiz tabloları + panel çıktıları (~2 dk)
python -m pytest                            # hepsi geçmeli
```

`guncelle.py --sahte` sonunda bir özet yazar; her adımın yanında ✓ görmelisiniz. ✗ varsa ayrıntı
`loglar/guncelle_<tarih>.log` dosyasındadır.

### Gerçek veri (yalnızca mağaza sahibi)

1. `.env.example` dosyasını `.env` adıyla kopyalayın ve doldurun:

   | değişken | nereden | ne için |
   |---|---|---|
   | `TRENDYOL_SATICI_ID`, `TRENDYOL_API_KEY`, `TRENDYOL_API_SECRET` | satıcı paneli → Hesap Bilgilerim → Entegrasyon Bilgileri | veri çekimi |
   | `TRENDYOL_MAGAZA_ADI` | mağaza profil adresi: `trendyol.com/magaza/profil/<bu>-m-<satıcı id>` | yorumlar |
   | `MUSTERI_ID_TUZ` | kendiniz uydurun (uzun, rastgele bir metin) | müşteri ID'lerinin anonimleştirilmesi |
   | `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys | asistan ve cevap önerici (isteğe bağlı) |

2. İlk çekim ve hazırlık: `python guncelle.py`. İlk seferde geçmiş veri alınır; sonrakiler yalnızca son dönemi çeker.

`.env`, `veri/ham/`, `veri/gercek/` ve `ciktilar/gercek/` **hiçbir yerle paylaşılmaz** (GitHub, bulut, e-posta).
`MUSTERI_ID_TUZ` değişirse aynı müşteri farklı anonim ID alır; bir kez belirleyip değiştirmeyin.

---

## 3. Paneli açmak

```bash
python -m streamlit run web/app.py
```

Tarayıcıda `http://localhost:8501` açılır. Panel yalnızca bu bilgisayardan açılabilir; gerçek veri yerel ağa açılmaz.

**Kenar çubuğu:**
- **Veri:** "Gerçek mağaza" ya da "Sahte (demo)". Yalnızca bilgisayarda bulunan veri setleri listelenir; ekip
  üyelerinde yalnızca sahte görünür.
- **Son güncelleme:** çıktıların en son ne zaman üretildiği ve verinin hangi tarihe kadar olduğu. "⚠️ bazı adımlar
  hata verdi" görünüyorsa [Sorun giderme](#7-sorun-giderme) bölümüne bakın.

Gerçek veri seçiliyken ekran görüntüsü paylaşmayın.

---

## 4. Sayfalar

Her sayfa en altta **🎯 Karar** kutusuyla biter: o sayfadan çıkan somut aksiyonlar.

### Mağaza

**🏠 Genel Bakış**: haftanın ilk bakılacak sayfası.
- Ana göstergeler: son 30 gün, önceki 30 günle değişim. Yeşil/kırmızı ok değişimin **iyi mi kötü mü** olduğunu
  gösterir (iade oranındaki artış kırmızıdır). Göstergenin üzerine gelince önceki dönemin değeri görünür.
- Sağlık skoru (0–100) ve bileşenleri, son 26 tam haftanın net satışı, en önemli 5 uyarı, bu haftanın ilk 5 aksiyonu.
- **📄 Haftalık raporu indir (PDF):** 2 sayfalık özet; ortakla veya muhasebeciyle paylaşmak için.

**✅ Aksiyon Planı**: bu haftanın yapılacakları.
- Öncelik = beklenen aylık katkı payı × güven. Toplam etki bir **üst sınırdır**; etkiler kısmen örtüşür.
- Her aksiyonun "Kanıt ve hesap" bölümünde: neden önerildiği, TL etkisinin nasıl hesaplandığı, varsayımlar, kaynak.
- Soldaki kutuyla aksiyonu **yapıldı** olarak işaretleyin (bu bilgisayarda saklanır).
- Tüm tavsiyeler alan, güven ve "yalnızca etkisi ölçülenler" ile süzülebilir; plan `.md`, liste `.csv` olarak iner.

**👕 Ürünler**: hangi ürüne ne yapılmalı.
- Portföy matrisi: yatay eksen net satış, dikey eksen katkı marjı. Sağ üst: koruyun · sağ alt: çok satıyor ama
  marjı düşük (fiyat, indirim, iade) · sol üst: kârlı ama az satıyor (görünürlük) · sol alt: gözden geçirin.
- Ürün listesi durum (iyi / dikkat / sorunlu), kategori ve etiketle (zarar ediyor, yüksek iade, kalıbı dar …) süzülür.
- Ürün sağlık kartı: satış, katkı payı, iade, kalıp, müşteri sesi, stok ve o ürüne özel tavsiyeler.

### Analiz ve araçlar

**📏 İade ve Beden**
- Son 90 günün iade oranı, iade nedenleri ve kategoriye göre iade oranı. İade oranı yalnızca teslimin üzerinden 21
  gün geçmiş satırlardan hesaplanır (henüz iade süresi dolmamış siparişler oranı düşük göstermesin diye).
- **Kalıp tablosu:** beden iadelerinin çoğu "küçük geldi" ise ürün *dar*, "büyük geldi" ise *bol* etiketlenir
  (en az 5 beden iadesi gerekir). Zayıf bir sinyaldir; beden iadesi sayısıyla birlikte okuyun.
- **Beden önerici:** boy ve kilo girin; ürün seçerseniz kalıbı dar/bol üründe öneri bir beden kaydırılır. Gerçek
  veride doğrulanan araçtır: satıcının önerdiği bedenle %45–50 tam, %94–96 ±1 beden aynı.

**📦 Talep ve Stok**
- **Tedarik süresi** ve **stok kaç hafta yetsin** değerlerini girin; tablo her ürün için tahmini tükenme tarihini
  ve önerilen sipariş miktarını (`hız × (tedarik + hedef) − stok`) hesaplar.
- Satış hızı geçen haftanın satışıdır. Gerçek testte talep modelinden daha isabetli çıktı; model tahmini yalnızca
  karşılaştırma için gösterilir.
- Stoğu 900 ve üzeri girilmiş ürünler "temsili stok" sayılır ve tabloda yer almaz: gerçek stoğu girmeden tükenme
  hesaplanamaz.

**💰 Finans ve Senaryo**
- Katkı payı şelalesi: net satıştan iadeler, komisyon, kargo, platform payı ve iade kargosu düşülür
  (ürün maliyeti hariç).
- **Ne olur?** kaydırıcıları: beden iadeleri / tüm iadeler azalırsa, ek indirim (ve esneklik), komisyon değişimi,
  desi azalışı. İsterseniz ürün maliyetini oran olarak girip net kârı da görün.
- Esneklik verinizden ölçülemedi; nedeni sayfadaki "Esneklik neden ölçülemedi?" bölümünde.

**💬 Müşteri Sesi**
- Yorum puanları, şikâyet içeren yorum payı ve şikâyet konuları (beden/kalıp, kumaş/kalite, kargo/paket …).
  5 yıldızlı bir yorumda da şikâyet olabilir; model puandan çok metne bakar.
- **Cevap önerici:** son sorulardan birini seçin ya da yazın, ürünü seçin, **Taslak oluştur**'a basın. Beden ve
  stok bilgisi kodla hesaplanır; Claude yalnızca metni yazar. Yanlış bedenli taslak otomatik olarak şablona döner.
  **Taslağı Trendyol'a yapıştırmadan önce okuyun.**

### Asistan

**🤖 Asistan**: mağazanın verisiyle Türkçe sohbet. `.env` içinde `ANTHROPIC_API_KEY` gerekir.
- Örnek sorular: "Bu hafta ilk ne yapmalıyım?", "İade oranı en yüksek kategori hangisi?", "Son 6 ayın net
  satışını aylık grafikte göster", "Beden iadelerini %30 azaltırsam ayda ne kazanırım?"
- Sayılar her zaman araçlarla (metrik, salt okunur SQL, senaryo …) hesaplanır. Her cevabın altında **Kullanılan
  araçlar** açılarak hangi sayının nereden geldiği görülür.
- Dönem belirtin ("son 30 günde"); belirtilmezse son 90 gün kullanılır.
- Maliyet: Haiku 5.5 ile soru başına yaklaşık 0,08 sent; sohbetin toplam maliyeti sağ üstte görünür.
- Gerçek veride araç sonuçları (satış rakamları, yorum metinleri) Anthropic API'ye gönderilir; müşteri kimlikleri
  anonimdir.

### Şeffaflık

**🔬 Model Doğrulama**: her modelin gerçek veride basit bir referansı geçip geçmediği. Geçemeyen modellerin yerine
panelde referans yöntem kullanılır; bu bir hata değil, ölçülmüş bir bulgudur. Ayrıntı:
[rapor/02_dogrulama.md](rapor/02_dogrulama.md).

---

## 5. Günlük kullanım (gerçek veri)

**Önerilen haftalık akış (15 dakika):**
1. **Genel Bakış:** göstergelerde kırmızı ok ve uyarı var mı?
2. **Aksiyon Planı:** ilk 3–5 aksiyonu uygulayın, yaptıklarınızı işaretleyin.
3. **Talep ve Stok:** tedarik süresinden önce tükenecek ürün var mı?
4. **Müşteri Sesi:** bekleyen beden sorularını cevap önericiyle cevaplayın.
5. Haftalık PDF raporu indirin ve saklayın.

### Verileri güncellemek

| komut | ne yapar |
|---|---|
| `python guncelle.py` | günlük güncelleme: çekim → temizleme → analiz → panel çıktıları (pazartesileri yorumlar da çekilir) |
| `python guncelle.py --haftalik` | yorumlar dahil |
| `python guncelle.py --sadece finans,iadeler` | yalnızca bu kaynaklar |
| `python guncelle.py --cekmeden` | API'ye istek atmadan yalnızca temizleme + analiz |
| `python guncelle.py --uretmeden` | panel çıktılarını üretmeden |
| `python calistir.py --veri gercek` | yalnızca panel çıktıları (~2 dk) |
| `python calistir.py --veri gercek --sadece stok,tavsiye` | yalnızca bu adımlar |

Panel açıkken güncelleme yapılabilir; panel yeni veriyi kendiliğinden fark eder ("Son güncelleme" değişir).
Modeller güncellemede yeniden eğitilmez; model doğrulama sonuçları sabittir.

**Her gün otomatik çalıştırma (Windows Görev Zamanlayıcı):** komut [README.md](../README.md#her-gün-otomatik-çalıştırma-windows-görev-zamanlayıcı)'de.

### Paneli açmadan (komut satırından)

```bash
python -m analiz.durum --veri gercek                    # sağlık skoru + içgörüler
python -m tavsiye.motor --veri gercek                   # tavsiyeler + haftalık aksiyon planı
python -m tavsiye.urun_karti --veri gercek              # ürün sağlık kartları
python -m tavsiye.haftalik_rapor --veri gercek          # haftalık PDF rapor
python -m analiz.senaryo --veri gercek --beden-iade-azalis 0.5   # ne olur?
python -m asistan.sohbet --veri gercek --soru "Bu hafta ne yapmalıyım?"
```

Çıktılar `ciktilar/<veri>/` altına yazılır.

---

## 6. Sayıları doğru okumak

- **Katkı payı ürün maliyeti hariçtir.** Gerçek kârı görmek için Finans ve Senaryo'da maliyet oranını girin.
- **Tavsiyelerin TL etkisi bir tahmindir ve üst sınırdır.** Güven etiketi (🟢 yüksek, 🟡 orta, 🔴 düşük),
  dayandığı yöntemin gerçek veride doğrulanıp doğrulanmadığını gösterir.
- **Son hafta / ay yarım olabilir.** Grafikler yalnızca tam haftaları gösterir; asistan yarım dönem için uyarır.
- **Az örnekli oranlar gizlenir.** Yeterli teslimi olmayan ürün ve kategorilerde iade oranı boş kalır.
- Metriklerin tanımları: [METRIKLER.md](METRIKLER.md) · tavsiye kuralları: [TAVSIYE_KURALLARI.md](TAVSIYE_KURALLARI.md).

---

## 7. Sorun giderme

| belirti | neden / çözüm |
|---|---|
| "Bazı model çıktıları yok" uyarısı | panel çıktıları üretilmemiş: `python calistir.py` (uyarıda eksik adımın komutu yazar) |
| Kenar çubuğunda "Çıktılar henüz üretilmedi" | `python calistir.py` |
| Kenar çubuğunda "⚠️ bazı adımlar hata verdi" | `ciktilar/<veri>/uretim.json` içinde hangi adımın hata verdiği yazar; o adımı `--sadece <adım>` ile yeniden çalıştırın |
| Asistan "`ANTHROPIC_API_KEY` yok" diyor | `.env` dosyasına anahtarı ekleyin; diğer sayfalar anahtarsız çalışır |
| Veri seçiminde "Gerçek mağaza" yok | `veri/gercek/` yok: ekip üyelerinde normaldir; mağaza sahibi `python guncelle.py` çalıştırmalı |
| Talep ve Stok tablosunda ürün az | stoğu 900 ve üzeri girilmiş ürünler temsili sayılır; Trendyol'da gerçek stoğu girin |
| `streamlit` / `pytest` komutu bulunamıyor | `python -m streamlit …`, `python -m pytest` şeklinde çalıştırın; sanal ortamın etkin olduğundan emin olun |
| İlk çalıştırma uzun sürüyor | Türkçe BERT ve embedding modelleri ilk kullanımda iner (~1 GB); sonraki çalıştırmalar hızlıdır |
| `guncelle.py` HTTP 429 yazıyor | Trendyol istek sınırı; betik bekleyip kendisi yeniden dener |
