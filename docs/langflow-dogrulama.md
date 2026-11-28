# Langflow doğrulaması

**Kontrol tarihi:** 28 Kasım 2026. Makine kaydı UTC ile [validation-report.json](validation-report.json) içindedir.

Katılımcı yolu [langflow.aiweekend.net](https://langflow.aiweekend.net) üzerinde hesap açmak, JSON dosyalarını içe aktarmak ve resmî PDF'yi yüklemektir. PDF okuma, sayfalara ayırma ve parçalama Langflow sunucusunda yapılır. Katılımcının Python kurması, hazırlama betiği çalıştırması veya CSV/TXT üretmesi gerekmez.

**Aşağıdaki testler, hazırlayanın yerel Langflow 1.13.3 doğrulama ortamında yapıldı. Paylaşılan sitenin hesabı, sürümü veya çalışması bu testlerle doğrulanmış sayılmaz.** Bu ortam bir katılımcı ön koşulu değildir.

## Akış dosyaları

Standart kart tanımları kurulu Langflow 1.13.3 paletinden alındı. Grafikler, Türkçe notlar, promptlar, **PDF Kaynağı** ve **Context Penceresi** bu atölye için oluşturuldu. Referans atölyenin akış kodları kopyalanmadı. Özel kartların kodu JSON dosyalarına gömülüdür; katılımcı ayrıca bir `.py` dosyası yüklemez.

Her son sürüm gerçek Langflow API'sine yüklendi, ardından kaydedilen grafik geri okundu. Düğüm, bağlantı ve görünüm JSON'ları teslim edilen dosyalarla birebir eşleşti.

| Dosya | Çalışan bileşen | Not | Tipi denetlenen bağlantı | Import | Geri okuma |
|---|---:|---:|---:|---:|---:|
| `01-indeks.json` | 4 | 1 | 3 | 201 | 200, birebir |
| `02-rag.json` | 8 | 1 | 8 | 201 | 200, birebir |
| `03-hafiza.json` | 11 | 1 | 12 | 201 | 200, birebir |
| `04-tam-context.json` | 7 | 1 | 6 | 201 | 200, birebir |

Langflow'un kendi `Graph.from_payload` kurucusu dört grafiği de kabul etti. Kaynak çıktı ve hedef girdi tipleri denetlendi. Özel kartların gömülü kodları `components/` dosyalarıyla aynı; gizli anahtar, yüklenmiş dosya yolu ve kişisel oturum bilgileri teslim edilen JSON'larda boş bırakıldı.

## Gerçek PDF yükleme ve parçalama

[PDF Kaynağı](../components/pdf_source.py), Langflow'un `BaseFileComponent` sınıfını kullanır. Mevcut dosya seçici, storage okuma ve kullanıcı/dosya kapsamı kontrolleri korunur. Kart herhangi bir URL'den dosya indirmez. Katılımcının yüklediği PDF'nin SHA-256 özeti doğrulanmış kaynak listesiyle eşleştirilir; kaynak kimliği, ürün ailesi, sürüm ve sayfa kapsamı buradan gelir. Farklı veya güncellenmiş bir PDF açık bir hata üretir.

PDF okuma için kullanılan `pypdf`, doğrulanan LFX 1.13.3 ortamının mevcut bağımlılığıdır. Testte `pypdf 6.21.4` kullanıldı; bu akış için ek paket kurulmadı.

WF kılavuzu dosya API'sine yüklendi: HTTP **201**. `01` akışı **PDF Kaynağı kartında duracak şekilde** çalıştırıldı: HTTP **200**, kart sonucu **`valid=true`**. Fiziksel PDF sayacıyla **383 sayfadan 463 parça** üretildi. Tablonun on sütunu:

`text`, `source_id`, `source_title`, `source_url`, `source_version`, `source_sha256`, `model`, `pdf_page`, `language`, `id`.

Her parçanın metninde ayrıca kaynak başlığı, model ailesi, sürüm, fiziksel sayfa ve bağlantı vardır. Varsayılan parça gövdesi en fazla **2.000 karakter**, örtüşme **240 karakter** olacak şekilde bölünür; bir parça farklı PDF sayfalarını birleştirmez. Kaynak başlığı bu gövdeye ayrıca eklenir. Bu koşum Knowledge Base'e ulaşmadı; embedding isteği veya indeksleme yapılmadı.

Üç dosyanın aynı bileşenin doğrudan metotlarıyla yapılan veri hazırlama kontrolü:

| Kaynak | PDF'nin tamamı | Seçili sayfa aralığı | Metin içeren seçili sayfa | Parça |
|---|---:|---|---:|---:|
| Epson L6270 ailesi | 253 | 1–253 | 253 | 285 |
| Epson WF-4820 ailesi | 383 | 1–383 | 383 | 463 |
| ASUS RT-AX88U | 139 | 1–116 | 116 | 119 |

Bu tablodaki L6270 ve ASUS kontrolleri dosya API'sinde uçtan uca koşum değildir. Her dosyanın hash'i manifestle eşleşti; seçili fiziksel sayfa numaraları doğrulandı. `pypdf` bazı gömülü özel fontlar için isteğe bağlı `fontTools` uyarısı verdi; bütün seçili sayfalardan metin çıkarıldı. Özel simgelerin, tabloların ve çizimlerin eksiksiz okunması bu kontrollerle kanıtlanmış değildir. OCR kullanılmaz.

## Aynı PDF'nin tam context karşılaştırması

`04` aynı yüklenmiş WF PDF'siyle **Context Penceresi kartında duracak şekilde** çalıştırıldı. PDF Kaynağı ve Context Penceresi **`valid=true`** döndürdü. Bu dal her seçili sayfayı yalnız bir kez birleştirir; parça örtüşmeleri tam metne tekrar eklenmez.

Kaynak başlıkları dahil ölçülen metin **739.100 karakter** oldu. Doğrulama sunucusu sürecinde `cl100k_base` tokenizer'ı zaten yüklü olduğu için **300.537 token** da ölçülebildi. Bu yalnızca kaynak metnidir; sistem talimatı, kullanıcı sorusu, sohbet geçmişi ve üretilecek cevap dahil değildir. Seçilen cevap modelinin tokenizer'ı ve faturalandırması farklı olabilir.

[Context Penceresi](../components/context_meter.py) iki ayrı çıktı verir:

- **Context → modele:** gelen metnin aynısı. Otomatik kesme veya özetleme yapılmaz.
- **Ölçüm → ekrana:** karakter sayısı, sunucu sürecinde hazırsa token sayısı ve okunabilir önizleme. Önizleme kısaltılırsa bu açıkça belirtilir; modelin metni kısalmaz.

Son kod tokenizer indirmeyi veya yüklemeyi başlatmaz. `cl100k_base` süreçte hazır değilse karakter sayısıyla devam eder ve gerçek model kullanımını **Traces** ekranından kontrol etmeyi söyler. Hazır tokenizer dalı ve boş tokenizer kaydı dalı ayrı ayrı kontrol edildi; bileşenin `get_encoding()` çağırmadığı da denetlendi. Katılımcının token sayacı için paket kurması gerekmez.

Tam metnin aynen geçirilmesi ve yalnız inceleme önizlemesinin kısaltılması doğrudan bileşen kontrolünde doğrulandı. Langflow build API'si uzun metinleri kendi sonuç önizlemesinde ayrıca kısaltır; **739.100 karakter**, bu kısa API önizlemesinin uzunluğu değil, akış içinde sonraki karta ulaşan kaynak metninin ölçümüdür.

## Kaynak bilgisinin korunması

Langflow'un standart Knowledge kartının satır dönüştürme metodu ve standart Parser üç örnek satırla denendi. Kimlik, model ailesi, sürüm, kaynak adresi ve fiziksel PDF sayfası korundu. Parser'ın `{content}` çıktısı kaynak başlığını ve sayfa bilgisini aynı metinle taşıdı.

Bu bir veri dönüşümü kontrolüdür. Örnek satırlar benzerlik aramasıyla seçilmedi; aramanın doğru belgeyi bulduğunu gösteren bir deney değildir.

## Katılımcının hesap içinde yapacağı ayarlar

JSON dosyaları bilgi tabanını, yüklenen PDF'leri veya API anahtarlarını taşımaz. İçe aktardıktan sonra:

1. Eğitmenin belirttiği sağlayıcı kimlik bilgisini Langflow ayarlarına ekleyin. OpenAI `text-embedding-3-small` embedding modelini seçilebilir hale getirin.
2. Knowledge bölümünde `ankaraofis_wf` bilgi tabanını oluşturun; SQLite ve bu embedding modelini seçin.
3. **01:** PDF Kaynağı'na resmî WF PDF'sini yükleyin. Parçaları inceleyin; Knowledge kartında aynı bilgi tabanını seçip bir kez indeksleyin. `id` tanımlayıcı, `text` vektörlenecek sütundur.
4. **02 ve 03:** aynı bilgi tabanını ve cevap modelini seçin. Model alanları boş bırakılmıştır. `03` içinde arama sorusunu yeniden yazan ikinci model kartını da ayarlayın.
5. **04:** aynı PDF'yi yükleyin. `02` ile aynı soru, cevap modeli ve üretim ayarlarını kullanın. Önce PDF/Context kartını çalıştırarak metin boyutunu görebilirsiniz.

L6270 örneğine geçerken onun PDF'siyle ayrı bir bilgi tabanı kurun ve yeni bir sohbet oturumu açın. Ortak bir kılavuzdaki model ve işletim sistemi koşulları yine kontrol edilmelidir.

## Test edilmemiş alanlar

**Embedding, indeksleme, vektör araması, LLM cevabı ve LLM ile soru yeniden yazma çalıştırılmadı.** Sağlayıcı API anahtarı kullanılmadı. Cevap doğruluğu, top-k isabeti, çok oturumlu hafıza davranışı, süre veya maliyet konusunda uçtan uca sonuç iddia edilmez. Bunlar [tests/questions.json](../tests/questions.json) ile gerçek hesapta değerlendirilecek.

`03` son altı sohbet mesajını kullanacak şekilde ayarlanmıştır. Session ID alanları boştur; mevcut Langflow oturumu kullanılır. Context inceleme mesajları geçmişe kaydedilmez. Bu akış, oturumlar arasında kişisel profil hafızası oluşturmaz.

Akışlarda sorudan otomatik model çıkarıp veritabanına uygulayan bir filtre yoktur. Prompttaki model kontrolü veritabanı filtresi değildir. İlk demo ayrı WF bilgi tabanıyla başlar. Çoklu ürün geliştirmesinde metadata filtrelemesi ayrıca yapılandırılmalı ve doğrulanmalıdır; tabloda `model` sütununun bulunması tek başına filtreyi etkinleştirmez.

**Paylaşılan sitenin tarayıcıda çalıştırılması, canvas'ın görsel denetimi ve gerçek Langflow ekran görüntüleri tamamlanmadı.** JSON içinde düzenlenebilir düğüm konumları vardır; görsel yerleşimin kontrol edildiği iddia edilmez. Sunumda çizim kullanılacaksa akış şeması olarak adlandırılmalıdır.

## Kayıtlar

[validation-report.json](validation-report.json), son dosyaların SHA-256 özetlerini, API durumlarını ve kapsamı içerir. Önceki CSV/TXT hazırlama yoluna ait kayıt [history/validation-report-csv-2026-11-27.json](history/validation-report-csv-2026-11-27.json) altında tutulur; oradaki parça ve token sayıları bu sürümün sonuçları değildir.

Standart bileşenlerin lisansı [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) içindedir. İlgili resmî belgeler: [akış API'si](https://docs.langflow.org/api-flows), [dosya okuma](https://docs.langflow.org/read-file), [Knowledge Base](https://docs.langflow.org/knowledge-base), [Message History](https://docs.langflow.org/message-history).
