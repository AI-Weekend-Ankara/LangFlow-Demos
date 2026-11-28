# Langflow doğrulaması

**Kontrol tarihi:** 28 Kasım 2026, Türkiye saati. Makine kaydı UTC ile `validation-report.json` içindedir.

Bu pakette dört özgün Langflow akışı var. Standart bileşen tanımları, kurulu **Langflow 1.13.3** paletinden alındı. Grafikleri, Türkçe notları, promptları ve küçük **Context Penceresi** bileşenini bu atölye için yazdık. Referans atölyenin akış kodları kopyalanmadı.

## Neyi doğruladık?

Her dosya gerçek yerel Langflow API'sine yüklendi. İlk yüklemeler HTTP **201**, son düzenlemeler HTTP **200** döndürdü. Kaydedilen akışlar API'den tekrar okundu; düğüm, bağlantı ve görünüm JSON'ları teslim edilen dosyalarla birebir eşleşti.

| Dosya | Çalışan bileşen | Not | Tipi denetlenen bağlantı | Import | Kaydedilen grafiği geri okuma |
|---|---:|---:|---:|---:|---:|
| `01-indeks.json` | 3 | 1 | 2 | 201 | 200, birebir eşleşme |
| `02-rag.json` | 8 | 1 | 8 | 201 | 200, birebir eşleşme |
| `03-hafiza.json` | 11 | 1 | 12 | 201 | 200, birebir eşleşme |
| `04-tam-context.json` | 7 | 1 | 6 | 201 | 200, birebir eşleşme |

Langflow'un kendi `Graph.from_payload` kurucusu dört grafiği de kabul etti. Her bağlantının kaynak çıktı tipi ve hedef girdi tipi ayrıca karşılaştırıldı. Akışlardaki gizli anahtar alanları boştur.

### Gerçek CSV okuma

Hazırlanan `chunks-epson-wf-4820-tr.csv`, yerel Langflow'un dosya API'sine yüklendi. `01` akışı **Read File bileşeninde duracak şekilde** çalıştırıldı. Bileşen `valid=true` döndürdü; **458 satır ve 10 sütun** okundu:

`id`, `text`, `source_id`, `source_title`, `source_url`, `source_version`, `source_sha256`, `model`, `pdf_page`, `language`.

Bu koşum Knowledge Base'e ulaşmadı; embedding isteği veya indeksleme yapılmadı.

### Kaynak bilgisinin korunması

Langflow'un standart Knowledge bileşeninin satır dönüştürme metodu ve standart Parser bileşeni üç örnek satırla denendi. Kimlik, model, kaynak adresi ve fiziksel PDF sayfası korundu. Parser'ın `{content}` çıktısında, hazırlama betiğinin eklediği kaynak başlığı ve sayfa bilgisi aynı kaldı.

Bu bir veri dönüşümü kontrolüdür. Örnek satırlar benzerlik aramasıyla seçilmedi; aramanın doğru belgeyi bulduğunu gösteren bir deney olarak kullanılmamalıdır.

### Context Penceresi

`components/context_meter.py`, gerçek `/api/v1/custom_component` endpoint'inde HTTP **200** ile oluşturuldu. Bileşen iki ayrı çıktı verir:

- **Context → modele:** gelen metnin aynısı. Otomatik kesme veya özetleme yapılmaz.
- **Ölçüm → ekrana:** kaynak metninin token/karakter sayısı ve okunabilir önizlemesi. Önizleme kısaltılırsa bu açıkça belirtilir; modelin metni kısalmaz.

WF kılavuzunun kaynak başlıkları eklenmiş tam metniyle yapılan kontrolde **750.589 karakter ve 306.475 `cl100k_base` token** ölçüldü. Bu yalnızca kaynak metnidir; sistem talimatı, kullanıcı sorusu, sohbet geçmişi ve üretilecek cevap dahil değildir. Seçilen cevap modelinin tokenizer'ı ve faturalandırması farklı olabilir.

## Kullanıcının tamamlayacağı kurulum

JSON dosyaları bilgi tabanını, yüklenen dosyaları veya API anahtarlarını taşımaz. İçe aktarmadan sonra:

1. **Model Providers:** OpenAI kimlik bilgisini ekleyin; `text-embedding-3-small` embedding modelini kullanılabilir hale getirin.
2. **Knowledge:** `ankaraofis_wf` bilgi tabanını oluşturun; SQLite ve bu embedding modelini seçin.
3. **01:** Read File'a `chunks-epson-wf-4820-tr.csv` yükleyin, aynı bilgi tabanını seçin ve bir kez indeksleyin. `id` tanımlayıcı, `text` vektörlenecek sütundur.
4. **02 ve 03:** aynı bilgi tabanını seçin. Language Model seçim alanları boş bırakılmıştır; provider/model seçin. `03` içinde arama sorusunu yeniden yazan ikinci bir Language Model kartı da vardır.
5. **04:** Read File'a `full_context-epson-wf-4820-tr.txt` yükleyin. Karşılaştırmada `02` ile aynı cevap modelini ve üretim ayarlarını kullanın.

L6270 örneğine geçerken onun CSV'siyle ayrı bir bilgi tabanı kurun ve yeni bir sohbet oturumu açın. Ürün ailesini ayırmak, ortak bir kılavuzdaki model ve işletim sistemi koşullarını kontrol etme gereğini ortadan kaldırmaz.

## Bilinen sınırlar

**Embedding, indeksleme, vektör araması, LLM cevabı ve LLM ile soru yeniden yazma çalıştırılmadı.** API anahtarı kullanılmadı. Dolayısıyla cevap doğruluğu, top-k isabeti, çok oturumlu hafıza davranışı, süre veya maliyet konusunda uçtan uca bir sonuç iddia etmiyoruz. Bunlar `tests/questions.json` ile gerçek kurulumda değerlendirilecek.

`03` son altı sohbet mesajını kullanacak şekilde ayarlanmıştır. Session ID alanları boş bırakılır; mevcut Langflow oturumu kullanılır. Context inceleme mesajları geçmişe kaydedilmez. Bu akış bir kullanıcı profili veya oturumlar arası kişisel hafıza sistemi oluşturmaz.

Akışlarda sorudan otomatik model çıkarıp veritabanına uygulayan bir filtre yoktur. Prompttaki model kontrolü veritabanı filtresi değildir. İlk demo bu nedenle ayrı WF bilgi tabanıyla başlar. Çoklu ürün geliştirmesinde metadata filtrelemesi ayrıca yapılandırılmalı ve doğrulanmalıdır; CSV'de `model` sütununun bulunması tek başına filtreyi etkinleştirmez.

**Canvas'ın tarayıcıda görsel denetimi ve gerçek Langflow ekran görüntüleri alınamadı.** JSON içinde düzenlenebilir düğüm konumları vardır; görsel yerleşimin kontrol edildiği iddia edilmez. Sunumda bu aşamada kullanılacak çizim, açıkça akış şeması olarak adlandırılmalıdır.

## Kayıtlar

[validation-report.json](validation-report.json) dosyası sürümü, her akışın SHA-256 özetini, API durumlarını ve kontrol kapsamını içerir. Standart bileşenlerin lisansı [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) içindedir.

İlgili resmî belgeler: [akış API'si](https://docs.langflow.org/api-flows), [Read File](https://docs.langflow.org/read-file), [Knowledge Base](https://docs.langflow.org/knowledge-base), [Message History](https://docs.langflow.org/message-history).
