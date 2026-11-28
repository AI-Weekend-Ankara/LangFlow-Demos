# Ankaraofis Store — Unutmayan Ajan

**AI Weekend 201 · RAG ve Hafıza**  
**Mustafa Kemal ALTUN · Insider One Ankara ofisi**

Müşterinin sorusu tek cümle. Cevabı ise yüzlerce sayfalık ürün kılavuzlarının bir yerinde.

Bu atölyede Ankaraofis Store için bir destek asistanı kuruyoruz. Önce bitmiş deneyimi gösterip sonra geri sarıyoruz: PDF nasıl parçalanıyor, ilgili metin nasıl bulunuyor ve “Peki Windows’ta?” sorusu önceki konuşmaya nasıl bağlanıyor?

## Başlangıç: yalnızca tarayıcı

**[langflow.aiweekend.net](https://langflow.aiweekend.net) adresinde hesap oluştur ve giriş yap.** Bütün çalışma ortak Langflow sunucusunda yapılır; bilgisayarına kurulum yapman gerekmez.

1. Aşağıdaki dört JSON dosyasını indir. Proje listesinde, sol kenardaki **Projects** başlığının sağında bulunan **yukarı ok** simgesine tıkla: **Upload a flow**. Simge, `+` düğmesinin hemen solundadır.
2. [Epson WF-4830 / WF-4820 kılavuzunu][wf] resmî adresinden indir.
3. Langflow ayarlarında model anahtarını ekle; **Knowledge** sayfasında `ankaraofis_wf` bilgi tabanını oluştur.
4. `01` akışındaki **PDF Kaynağı → PDF dosyaları** alanına kılavuzu yükle. Bilgi tabanını seçip indekslemeyi bir kez çalıştır.
5. `02` akışında aynı bilgi tabanını ve cevap modelini seç; **Playground**’da ilk sorunu sor.

**İlk soru:** “WF-4830 kullanıyorum. Renkli mürekkep bitti ama siyah var. Baskıya devam edebilir miyim?”

Boş akış düzenleyicisindeysen üstteki **Starter Project** yazısına tıklayarak proje listesine dön. JSON dosyasını açık Langflow penceresine sürükleyip bırakarak da içe aktarabilirsin. İlk yüklediğin dosya akışın `.json` dosyasıdır; PDF'yi daha sonra PDF Kaynağı kartına eklersin.

Ankaraofis Store kurgusal bir mağaza; kılavuzlar üreticilerin gerçek yayımları. Slack örnekleri eğitim için hazırlanmış konuşmalardır.

## İndireceğin dört akış

Dosya sayfasındaki **Download raw file** düğmesiyle JSON’u indir; ardından Langflow’a yükle.

| Akış | Ne gösterir? | Kullanacağın dosya |
|---|---|---|
| [01-indeks.json](flows/01-indeks.json) | PDF → sayfa bilgili parçalar → bilgi tabanı | WF kılavuzu PDF’si |
| [02-rag.json](flows/02-rag.json) | Soru → ilgili parçalar → görünen context → cevap | Yeni dosya yüklenmez; `01` bilgi tabanı kullanılır |
| [03-hafiza.json](flows/03-hafiza.json) | Son konuşma → açık arama sorusu → RAG | Aynı bilgi tabanı |
| [04-tam-context.json](flows/04-tam-context.json) | Aynı PDF’nin tüm kaynak metni → aynı cevap modeli | `01` içindeki PDF’nin aynısı |

Akışlar Langflow **1.13.3** için hazırlanmıştır. Tuvaldeki Türkçe notlar her adımın amacını anlatır. İçe aktarma sonrasında dosyalar, bilgi tabanı ve model seçimleri kendi hesabında yapılır.

## 1. Model anahtarını ekle

Eğitmenin paylaştığı sağlayıcı anahtarlarını Langflow ayarlarında kullan:

- **Settings → Global Variables** altında `OPENAI_API_KEY` adında, **Credential** türünde değişken ekle.
- **Settings → Model Providers → OpenAI** bölümünde anahtarı seç ve **Embedding Models** altında `text-embedding-3-small` modelini etkinleştir.
- Cevap modeli için eğitimde kullanılan sağlayıcıyı seç. Örneğin xAI kullanılacaksa onun anahtarı `XAI_API_KEY` adlı Credential olarak eklenir.

Her **Language Model** kartında model seçicisini kullan. `03-hafiza` içinde hem **C · Arama cümlesi** hem de **6 · Kaynaklı cevap üret** kartı ayrı ayrı seçilmelidir. Tam context karşılaştırmasında `02` ve `04` aynı cevap modelini kullanır.

## 2. PDF’yi bilgi tabanına ekle

1. Sol menüden **Knowledge → Add Knowledge** aç.
2. Adını `ankaraofis_wf` yap. Embedding modeli olarak **OpenAI / text-embedding-3-small**, depolama olarak **SQLite** seç.
3. `01-indeks` akışına dön. **PDF Kaynağı → PDF dosyaları** alanına indirdiğin WF PDF’sini yükle.
4. **Knowledge** kartında oluşturduğun `ankaraofis_wf` tabanını seç. Sütun ayarlarında `text` vektörlenecek içerik, `id` tanımlayıcıdır; kaynak ve sayfa alanları korunur.
5. İndeksleme kartını bir kez çalıştır. Sonra PDF Kaynağı kartının **Parçalar → indeks** çıktısını aç: her satırda metin, model ve PDF sayfası görünür.

**PDF Kaynağı ne yapıyor?** Belgeyi sunucuda okur, sayfa sınırlarını koruyarak parçalara ayırır ve kaynak başlıklarını ekler. Kaynak/model/sürüm dosyanın doğrulama değeriyle otomatik belirlenir. **Belge özeti** çıktısı hangi PDF’nin ve hangi kapsamın işlendiğini gösterir. Katılımcı CSV veya TXT hazırlamaz; bileşen akış JSON’unun içinde hazır gelir.

Başlangıç ayarları parça başına en fazla **2.000 karakter**, **240 karakter örtüşme**. Bunlar atölyede değiştirebileceğimiz ayarlar. Knowledge kartındaki **Chunk Size** ise embedding toplu işlem büyüklüğüdür; bu iki ayar farklı iş yapar.

Her müşteri sorusunda yeniden indeksleme yapman gerekmez. Kaynak PDF değiştiğinde bu adıma dönersin. “Kaynak sürümü değişti” hatası alırsan eğitmene haber ver; yeni belge ve sayfa hedefleri kontrol edilmelidir.

## 3. Sor, sonra cevabın kaynağını aç

`02-rag` akışında Knowledge kartına `ankaraofis_wf` seç, cevap modelini ayarla ve Playground’ı aç.

> WF-4830 kullanıyorum. Renkli mürekkep bitti ama siyah var. Baskıya devam edebilir miyim?

Cevap geldikten sonra şu sırayla incele:

1. **Knowledge çıktısı:** Hangi parçalar bulundu, hangi modele ve sayfaya ait?
2. **Context Penceresi → Ölçüm:** Modele tam olarak hangi kaynak metni gitti?
3. **Cevap:** Kaynak sayfası var mı, koşullar korunmuş mu?

Benzerlik skoru doğruluk yüzdesi değildir. Doğru cevabı değerlendirirken metni ve kaynak sayfasını birlikte kontrol ederiz.

## 4. “Peki Windows’ta?” diye devam et

`03-hafiza` akışında aynı bilgi tabanını ve iki model kartını seç. İlk soruyu bu akışın Playground’ında yeniden sor; ardından **aynı oturumda** devam et:

> Windows’ta nereden ayarlıyorum?

Akış son altı mesajdan yararlanarak kısa soruyu açık bir arama cümlesine dönüştürür, ardından ilgili belge parçalarını yeniden arar. Yeni bir oturum açıp yalnız bu kısa soruyu sorunca eksik cihaz/işlem bilgisini istemesini bekleriz.

Slack anlatımında her thread ayrı oturuma eşlenir. Kılavuzlar ürün bilgisidir; konuşma geçmişi müşterinin ne söylediğini taşır. Bu örnekte sabit bir ortak session ID kullanılmaz.

## 5. Tam PDF ile RAG’i karşılaştır

`04-tam-context` akışında **PDF Kaynağı** kartına `01` içindeki PDF’nin aynısını yükle. Bu kez **Tam metin → context** çıkışı bütün seçili kaynak metnini cevap promptuna taşır.

Önce **Context Penceresi → Ölçüm** çıktısını aç. Sonra `02` içindeki gerçek retrieval context’iyle karşılaştır. Soru, kaynak kapsamı ve cevap modeli aynı kalsın.

- Kaynak metninin karakter sayısı, sunucuda tokenizer zaten hazırsa token sayısı da **Context Penceresi** içinde görünür.
- Gerçek model kullanımını ve süreyi **Traces** üzerinden incele.
- İlk indeksleme maliyetini soru başına maliyetten ayrı tut.
- Tam metin model sınırını aşarsa bunu sonuç olarak göster; metni sessizce kısaltma.

Ekrandaki uzun önizleme kısalabilir; modele giden kaynak metni aynen korunur. Sayım `cl100k_base` ile kaynak metni içindir; sistem talimatı, soru, geçmiş ve sağlayıcının faturaladığı toplam girdi bundan farklı olabilir.

Sunucuda tokenizer henüz hazır değilse kart ek indirme başlatmaz; tahmin üretmeden karakter sayısını gösterir. Gerçek model kullanımını Traces’ten okursun.

## Diğer kılavuzlarla dene

İlk demo için yalnız WF PDF’si yeterli. Sonra aşağıdaki kaynaklardan birini **PDF Kaynağı** kartına yükleyebilirsin:

| Resmî PDF | Fiziksel sayfa | İşlenen kapsam | Örnek soru |
|---|---:|---|---|
| [Epson WF-4830 / WF-4820 / WF-C4810][wf] | 383 | 1–383 | “Renkli mürekkep bitti; siyah baskıya devam edebilir miyim?” |
| [Epson L6270 / ET-3850 / L6260 / ET-3800][l6270] | 253 | 1–253 | “Modemi değiştirdim, yazıcı bağlanmıyor.” |
| [ASUS RT-AX88U][asus] | 139 | Türkçe ana bölüm, 1–116 | “Misafir Wi-Fi ağı ofisin iç ağına erişmesin.” |

Üç PDF toplam **775 fiziksel sayfa**, seçili kapsam **752 sayfa**. Her ürün ailesi için ayrı bilgi tabanı oluşturmak başlangıcı kolaylaştırır: örneğin `ankaraofis_l6270`. L6270 demosuna geçerken bu tabanı seçip yeni sohbet aç. Bu sürümde sorudan otomatik ürün seçen bir yönlendirme yoktur.

Kaynak sürümleri ve resmî adresler [data/sources.json](data/sources.json) içinde. Ortak bir kılavuzdaki her özellik bütün modellere ait olmayabilir; cevaptaki model koşullarını kontrol et.

## Sahnede kullanacağımız notlar

- [Demo konuşma metni](docs/demo-senaryosu.md): ilk soru, takip soruları ve Slack örnekleri.
- [60 dakikalık sunum planı](docs/sunum-plani.md): tek TSX sunum için önerilen akış.
- [Kontrol soruları](tests/questions.json): kaynak sayfalarından doğrulanmış hedefler.
- [Doğrulama durumu](docs/langflow-dogrulama.md): gerçekleştirilen teknik kontroller ve canlı koşum kapsamı.

Ön araştırmadaki [metin ölçümleri](docs/source-measurements.json) **PyMuPDF** ile çıkarılmış metinlere aittir. Akışın PDF Kaynağı bileşeni sunucuda **pypdf** kullanır; metin, parça ve token sayıları farklı olabilir. Derste bileşenin o çalıştırmada gösterdiği değerleri kullanırız.

Aşamalı atölye yaklaşımı için [AI-Weekend/LangFlow-Demos](https://github.com/AI-Weekend/LangFlow-Demos) referans alındı. Bu örneğin grafikleri ve anlatımı Ankaraofis Store için hazırlandı. Depodaki `scripts/` ve `requirements-*.txt` dosyaları geliştirme araçlarıdır; katılımcı akışının parçası değildir.

## Sonraki oturum: Gmail ile MCP ve Tool Calling

**Ajanına Eller Ver** oturumunda Ankaraofis Store'a gelen destek e-postasını buluyor, seçilen mesajı okuyor ve Gmail'e bir yanıt taslağı kaydediyoruz.

- [Gmail MCP akışı](flows/gmail/04-gmail-mcp.json): Chat Input, Agent, MCP Tools ve Chat Output bağlantıları.
- [Gmail bağlantısı ve uygulama adımları](docs/gmail-langflow.md): hesap bağlantısı, uzak MCP sunucusu, araç seçimi ve Playground deneyi.

Bu örnek Composio'nun uzak Gmail MCP bağlantısını kullanır. Ders öncesinde test Gmail hesabı OAuth ile bağlanır ve oluşturulan gerçek MCP adresi Langflow'a eklenir. JSON dosyasındaki sunucu ve model alanları kendi hesabında seçilir. Atölye üç aracı kullanır: e-posta arama, mesaj okuma ve taslak oluşturma. Sunucu, gönderim aracını sunmayacak şekilde ayarlanır.

`flows/gmail/04-gmail-mcp.json` kursun dördüncü oturumudur. Yukarıdaki RAG karşılaştırma dosyası `flows/04-tam-context.json` ayrı bir deneydir.

[l6270]: https://download4.epson.biz/sec_pubs/l6270_series/useg/tr/manual.pdf
[wf]: https://download4.epson.biz/sec_pubs/wf-4820_series/useg/tr/manual.pdf?CNW=&EXE=&LGW=&OSV=&VER=&pageid=&tab=
[asus]: https://dlcdnets.asus.com/pub/ASUS/wireless/RT-AX88U/TR15856_RT-AX88U_UM_V4_WEB.pdf?model=RT-AX88U
