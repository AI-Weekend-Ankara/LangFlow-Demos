# Ankaraofis Store — Unutmayan Ajan

**AI Weekend 201 · RAG ve Hafıza**  
**Mustafa Kemal ALTUN · Insider One Ankara ofisi**

Müşterinin sorusu tek cümle. Cevabı ise yüzlerce sayfalık ürün kılavuzlarının bir yerinde.

Bu atölyede Ankaraofis Store için bir destek asistanı kuruyoruz. Önce bitmiş deneyimi gösterip sonra geri sarıyoruz: PDF nasıl okunuyor, anlamı bozmadan nasıl parçalanıyor, ilgili metin nasıl bulunuyor ve “Peki Windows’ta?” sorusu önceki konuşmaya nasıl bağlanıyor?

Ankaraofis Store kurgusal bir mağaza; kılavuzlar üreticilerin gerçek yayımları. Slack konuşmaları eğitim için hazırlanmış örnekler. Bu repo bir Slack botu veya canlı sipariş sistemi kurmaz.

## Hızlı yol

1. PDF’leri hazırlayın: aşağıdaki betik resmî adreslerden indirir, sürümünü doğrular, sayfa bilgisini koruyan bir CSV oluşturur.
2. `flows/` altındaki dört JSON’u **Langflow 1.13.3** içine yükleyin.
3. İlk denemede tek ürün ailesiyle başlayın: WF-4830 / WF-4820. İlgili CSV’yi seçin, Knowledge Base’i oluşturup bir kez doldurun.
4. RAG akışında ilk soruyu sorun, cevaptan önce getirilen parçaları açın.
5. Hafıza akışında aynı oturumda kısa bir takip sorusu sorun; yeni oturumda tekrar deneyin.

Akışların import ve bileşen doğrulama durumları `docs/validation-report.json` içinde kayıtlıdır. API anahtarları, yüklenmiş dosya yolları ve Knowledge Base kimlikleri başka kurulumlara taşınmadığından içe aktardıktan sonra seçilir. Gerçek embedding/LLM çağrısı yapılmadan bu paketi “canlı demo test edildi” diye değerlendirmeyin.

## Kullanacağımız PDF’ler

| Belge | PDF sayfası | İndekse alınan kapsam | Örnek soru |
|---|---:|---|---|
| [Epson L6270 / ET-3850 / L6260 / ET-3800][l6270] | 253 | 1–253 | “Modemi değiştirdim, yazıcı bağlanmıyor.” |
| [Epson WF-4830 / WF-4820 / WF-C4810][wf] | 383 | 1–383 | “Renkli mürekkep bitti; siyah baskıya devam edebilir miyim?” |
| [ASUS RT-AX88U][asus] | 139 | Türkçe ana bölüm, 1–116 | “Misafir Wi-Fi ağı ofisin iç ağına erişmesin.” |

Üç PDF toplam **775 fiziksel sayfa**. Seçili kapsam **752 sayfa**; ASUS’un diğer dil ve lisans ekleri indeks kapsamına dahil edilmez. Yalnız iki Epson belgesiyle başlamak isterseniz **636 sayfa** yeterli.

Kaynakların sürümleri, modelleri, resmî adresleri, sayfa aralıkları ve SHA-256 değerleri [data/sources.json](data/sources.json) içinde. Ortak bir kılavuzdaki her özellik bütün modellere ait olmayabilir; örneğin model ailesi etiketi tek başına bir özelliğin o cihazda bulunduğunu kanıtlamaz.

PDF’ler, çıkarılan metinler ve oluşturulan indeks bu repoya eklenmez. Hazırlama betiği bunları sizin yerel çalışma klasörünüzde oluşturur. Repoda özgün eğitim kodu, kaynak bağlantıları ve kısa değerlendirme hedefleri bulunur.

## 1. Belgeleri hazırlama

Python 3.12 ile doğrulandı. Terminali bu repo klasöründe açın:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-corpus.txt
python scripts/prepare_corpus.py
```

Windows PowerShell’de etkinleştirme satırı `.venv\Scripts\Activate.ps1` olur; diğer `python` komutları aynıdır.

Betik şu dosyaları üretir:

- `data/raw/`: doğrulanan kaynak PDF’ler.
- `data/generated/chunks.csv`: tüm seçili kaynaklardan, sayfa sınırını aşmayan parçalar.
- `data/generated/chunks-<source_id>.csv`: tek ürün ailesiyle çalışmak için ayrı dosyalar.
- `data/generated/full_context.txt`: aynı seçili kapsamın tamamı; kaynak ve sayfa başlıklarıyla.
- `data/generated/full_context-<source_id>.txt`: tek ürün ailesinin CSV dosyasıyla eşlenik tam metin.
- `data/generated/metrics.json`: gerçek sayfa, parça ve metin token ölçümleri.

İlk demo için yalnız WF ailesini hazırlamak da mümkün:

```bash
python scripts/prepare_corpus.py --sources epson-wf-4820-tr
```

Bu seçenekle tam metin ve RAG aynı kılavuz üzerinden karşılaştırılır. Kaynak kümesini değiştirdiğinizde yeni bir Knowledge Base seçin veya içeriğini kontrollü olarak yenileyin; eski ve yeni kapsamı fark etmeden birleştirmeyin.

**Parçalama:** en fazla 2.000 karakter, 240 karakter örtüşme; mümkün olduğunda satır veya paragraf sınırı. Sayfalar birbirine karıştırılmaz. Her parça kaynak başlığı, model ailesi, PDF sayfası ve resmî bağlantıyla gelir. Bu ayarlar evrensel doğrular değil, atölyede değiştireceğimiz başlangıç değerleridir.

**Kaynak güncellenirse:** hash eşleşmediğinde betik durur. Yeni PDF’yi inceleyip sayfa hedeflerini doğruladıktan sonra manifesti ve indeksi güncelleyin. Böylece aynı dosya adıyla farklı bir kılavuzun sessizce kullanılmasını önleriz.

## 2. Langflow’u açma

Etkinliğin hazır Langflow ortamı varsa orada **1.13.3** sürümünü kullanın. Kendi bilgisayarında kuracak eğitmen için minimal kurulum ve giriş adımları [Langflow kurulum belgesinde](https://docs.langflow.org/get-started-installation) açıklanır.

Bu repo için doğrulanan Python paketleri:

```bash
python -m pip install -r requirements-langflow.txt
```

Langflow’u resmî kurulum belgesindeki kullanıcı/parola ayarlarıyla başlatın; ortak sunucuda her katılımcının ayrı hesabı olsun. Model anahtarları Langflow’un Credential/Provider ayarlarında tutulur. Akış dosyalarının içine anahtar yazılmaz.

## 3. Akışları içe aktarma

JSON dosyalarını Langflow ana ekranındaki akış yükleme işlemiyle açın. Tuvaldeki Türkçe notları soldan sağa izleyin.

| Akış | Ne gösterir? | Ne zaman çalışır? |
|---|---|---|
| [01-indeks.json](flows/01-indeks.json) | Sayfa bilgili CSV → Knowledge Base | Kaynak hazırlanırken veya güncellenirken |
| [02-rag.json](flows/02-rag.json) | Soru → arama → görünen context → cevap | Her yeni soru |
| [03-hafiza.json](flows/03-hafiza.json) | Aynı oturum geçmişi → açık arama sorusu → RAG | Takip soruları |
| [04-tam-context.json](flows/04-tam-context.json) | Aynı kapsamın tüm metni → aynı cevap üretimi | Ölçümlü karşılaştırma |

**Knowledge Base hazırlığı:** Langflow’da Knowledge bölümünden bir bilgi tabanı oluşturun; embedding sağlayıcısını ve modelini seçin. Referans atölyeyle uyumlu başlangıç `text-embedding-3-small`. İndeks oluştururken ve ararken aynı embedding yapılandırmasını kullanın. CSV’de `text` alanını vektörleştirin, `id` alanını tanımlayıcı seçin; sayfa ve kaynak sütunlarını koruyun. Langflow 1.13’te Knowledge Base düğümündeki `Chunk Size`, embedding toplu işlem büyüklüğüdür; metnin 2.000 karakterlik parçalara ayrılması bu repodaki hazırlama adımında yapılır. [Bileşen açıklaması](https://docs.langflow.org/knowledge-base).

İçe aktarma sonrasında Read File düğümünde dosyayı tekrar seçin; Knowledge düğümlerinde aynı bilgi tabanını seçin. Her **Language Model** düğümünde model seçicisinden sağlayıcı ve model seçin. `03-hafiza` içinde **C · Arama cümlesi** ve **6 · Kaynaklı cevap üret** ayrı ayrı yapılandırılır. Sadece görünür model adı metnini değiştirmek seçiciyi yapılandırmış olmak değildir. Karşılaştırmanın iki tarafında aynı cevap modelini kullanın.

**İlk tur:** `ankaraofis_wf` adında ayrı bir bilgi tabanı oluşturup `chunks-epson-wf-4820-tr.csv` ile doldurun. `02` ve `03` akışlarında bu tabanı seçin; `04` akışında eşlenik `full_context-epson-wf-4820-tr.txt` dosyasını kullanın. Bu, kaynak kapsamını ürün ailesiyle sınırlar. L6270 demosunda ayrı bir `ankaraofis_l6270` tabanı ve onun eşlenik dosyaları kullanılır.

Bu sürümde sorudan otomatik model seçen bir filtre yoktur. Birden fazla ürün ailesini tek indekste birleştirdiğinizde yalnız prompta “doğru modeli seç” yazmak, veritabanı filtresi değildir. Langflow 1.13.3 Knowledge filtresi `source_metadata` etiketlerini kullanır; CSV’de `model` sütunu bulunması bu filtreyi kendiliğinden kurmaz. Gelişmiş örnekte her aileyi ayrı ingest adımında `metadata_json` etiketiyle yazın, ilgili filtreyi ekleyin ve dönen kaynakları kontrol edin.

## 4. Sahnedeki üç hareket

### Önce müşteri gibi kullanalım

> “WF-4830 kullanıyorum. Renkli mürekkep bitti ama siyah var. Baskıya devam edebilir miyim?”

Cevabın yanında kaynak sayfasını açın. Sonra “Windows’ta nereden?” diye devam edin. Beklenen kaynak hedefleri ve denetlenecek koşullar [tests/questions.json](tests/questions.json) içinde.

### Sonra masanın üstünü gösterelim

Context ölçüm düğümünün çıktısını açın. Burada modele gerçekten verilen kaynak metni görülür. **Benzerlik skoru doğruluk yüzdesi değildir.** Yanıtın koşullarını ve sayfasını kaynak metinden kontrol edin.

### Son olarak yeni konuşma açalım

Yeni bir oturumda yalnız “Windows’ta nereden?” yazın. Beklenen davranış eksik bilgiyi sormaktır. Başka müşterinin önceki görüşmesini yeni oturuma taşımayın. Slack anlatımında her thread ayrı oturuma eşlenir; ortak, sabit bir session ID bütün sınıf için kullanılmaz.

Doğal sahne metni [demo-senaryosu.md](docs/demo-senaryosu.md), 60 dakikalık önerilen TSX revizyonu [sunum-plani.md](docs/sunum-plani.md) içinde.

## 5. “Tüm PDF” ile RAG’i neye göre karşılaştırıyoruz?

Üç PDF’nin çıkarılmış ham metni, `cl100k_base` ile **415.443 token** olarak ölçüldü. ASUS’un seçili bölümünü kullanınca ham metin toplamı **406.317 token**. Kaynak başlıkları, örtüşmeler ve sohbet geçmişi bu iki sayıya dahil değil. Yeniden üretilebilir ayrıntılar [source-measurements.json](docs/source-measurements.json) içinde.

Bu, “PDF hiçbir modele sığmaz” anlamına gelmez. Geniş context modelleri uzun belgeler alabilir. Ölçeceğimiz fark, her soruda gönderilen kaynak metni, bulunabilen doğru kanıt ve toplam çalışma maliyetidir.

1. Aynı soru, aynı kaynak kapsamı, aynı model ve aynı üretim ayarlarını kullanın.
2. `04` akışında tam kaynak metnini, `02` akışında gerçekten getirilen parçaları gösterin.
3. Kaynak metni tokenını toplam API giriş tokenından ayırın. Gerçek kullanım ve süreyi Langflow Traces / sağlayıcı yanıtından kaydedin.
4. İndeksi hazırlama maliyetini soru başına maliyetten ayrı tutun. Sabit bir “kaç kat hızlı” sonucu yazmayın.
5. Tam metin modelin giriş sınırını aşıyorsa hata sonucunu gösterin; metni gizlice kesmeyin.

Gerçek retrieval çıktısını `retrieved-context.txt` olarak kaydettikten sonra aynı kapsam için:

```bash
python scripts/measure_context.py \
  --full data/generated/full_context-epson-wf-4820-tr.txt \
  --retrieved retrieved-context.txt
```

Bu betik de yalnızca kaynak metni ölçer; modele istek göndermez. Birkaç sayfanın elle seçilip sayılması ile gerçek top-k araması ayrı şeylerdir.

## Kontrol soruları

[tests/questions.json](tests/questions.json) içinde hedefleri kaynak PDF sayfalarından kontrol edilmiş sorular var. Doğru sayfa bulunması, tüm yanıtın doğru olduğu anlamına gelmez; koşulların korunması, doğru model ve eksik kanıtta durma ayrıca değerlendirilir.

Yerel hazırlama testleri:

```bash
python -m unittest discover -s tests -p 'test_*.py'
```

Canlı LLM testleri API anahtarı ve indeks gerektirir. Test sonucu dosyalarında “çalıştırılmadı” ile “başarısız” ayrıdır.

## Kaynaklar ve kapsam

Akışların aşamalı eğitim yaklaşımı için [AI-Weekend/LangFlow-Demos](https://github.com/AI-Weekend/LangFlow-Demos) incelendi. Bu paket Ankaraofis Store senaryosu için ayrıca yazıldı; referans repodaki atölye içeriğinin toplu kopyası değildir. Langflow bileşenleri Langflow’un kendi dağıtımından gelir; üçüncü taraf bileşenlerin lisansları kendilerinde kalır.

Üretici kılavuzları cihaz kullanımını anlatır. Ankaraofis Store’un iade politikası, güncel stok veya müşterinin sipariş durumu bu belgelerde bulunmaz. Bunlar için ayrı, yetkili veri kaynakları gerekir.

[l6270]: https://download4.epson.biz/sec_pubs/l6270_series/useg/tr/manual.pdf
[wf]: https://download4.epson.biz/sec_pubs/wf-4820_series/useg/tr/manual.pdf?CNW=&EXE=&LGW=&OSV=&VER=&pageid=&tab=
[asus]: https://dlcdnets.asus.com/pub/ASUS/wireless/RT-AX88U/TR15856_RT-AX88U_UM_V4_WEB.pdf?model=RT-AX88U
