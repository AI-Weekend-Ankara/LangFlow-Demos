# 04 · Ajanına Eller Ver — Gmail MCP

**AI Weekend 201 · Mustafa Kemal ALTUN · Insider One Ankara ofisi**

Ankaraofis Store'un destek kutusunda bir ileti var: “Yazıcı bağlanmıyor.” Asistan eğitim iletilerini bulur, seçtiğimiz mesajı okur ve eksik marka/model ile hata bilgisini isteyen bir cevap taslağı hazırlar. Sonucu Gmail'in **Taslaklar** klasöründe görürüz.

**[04-gmail-mcp.json dosyasını indir](../flows/gmail/04-gmail-mcp.json).** Bu dosya, dersin MCP/Tool Calling bölümü içindir; RAG karşılaştırmasındaki `04-tam-context.json` ayrı bir akıştır.

## Neler hazır, neler hesapta seçilecek?

Akışta **Chat Input → Agent → Chat Output** ve **MCP Tools / Toolset → Agent / Tools** bağlantıları hazırdır. Calculator ve Current Date ek araçları kapalıdır. Agent son altı sohbet mesajını kullanır; ortak bir sabit session ID yoktur.

Model, API anahtarı, MCP sunucusu ve Gmail hesabı JSON'a gömülmez. Gerçek çalışma için bir Gmail MCP bağlantısı gerekir. Bu örneğin somut sağlayıcısı **Composio Gmail** ve hesap için oluşturulmuş uzak MCP bağlantısıdır. Katılımcı bilgisayarına Python veya Node kurulmaz.

## Eğitmenin ders öncesi hazırlığı

1. [Composio](https://dashboard.composio.dev) üzerinde Gmail için bir **Auth Config** ve eğitim/test hesabı bağlantısı hazırla. Google yetkilendirmesi sağlayıcının bağlantı ekranında tamamlanır. Langflow'a bir URL yazmak tek başına Gmail izni vermez.
2. Gmail MCP yapılandırmasında yalnız aşağıdaki üç aracı aç. Sunucu tarafındaki araç izin listesi, derste gösterilecek işlem kapsamını belirler.
3. Bağlı kullanıcı/test hesabı için **sağlayıcının ürettiği gerçek MCP URL'sini** al. URL'yi sunucu kimliğinden tahmin ederek oluşturma. Gerekli `x-api-key` kimlik bilgisini Langflow'un Credential alanında sakla.
4. Test kutusunda `AIWeekend-Demo` etiketiyle birkaç örnek destek iletisi hazır bulunsun. Her katılımcı kendi yetkili test hesabını kullanmalı; bir kişinin kişisel posta kutusunu sınıfa ortak bağlantı yapma.

Composio, MCP yapılandırmalarının panelden yönetilmesini ve kullanıcıya özel URL üretilmesini belgeler. Yeni organizasyonlarda MCP için `x-api-key` gerekir. Genel tüketici bağlantısının URL'si ile bu üç araçla sınırlandırılmış yapılandırmanın URL'si aynı şey değildir. Kaynak: [Single Toolkit MCP](https://docs.composio.dev/docs/single-toolkit-mcp), [hesap bağlama](https://docs.composio.dev/docs/tools-direct/authenticating-tools).

Gmail'in OAuth izni ile MCP araç listesi farklı katmanlardır. Taslak oluşturma bir yazma işlemidir; Actions içinde Send'i kapatmak Google hesabına verilmiş OAuth izinlerini daraltmaz. Sağlayıcının varsayılan Gmail izinleri daha geniş olabilir; izin ekranındaki kapsamı okuyup eğitim hesabıyla çalışırız. Kaynak: [Composio Gmail](https://docs.composio.dev/toolkits/gmail).

| Dersteki iş | Gerçek Composio araç adı |
|---|---|
| Destek iletilerini ara | `GMAIL_FETCH_EMAILS` |
| Seçilen iletinin içeriğini oku | `GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID` |
| Gmail'de taslak oluştur | `GMAIL_CREATE_EMAIL_DRAFT` |

Gönderme, silme, yönlendirme ve etiket değiştirme araçları bu MCP yapılandırmasına eklenmez. Akıştaki yazılı talimat, sunucu araç izin listesinin yerine geçmez.

## Katılımcı: tarayıcıdan aç ve bağla

1. [langflow.aiweekend.net](https://langflow.aiweekend.net) hesabına giriş yap. JSON'u **Upload a flow** ile içe aktar. Kanvastaysan üstteki **Starter Project** yazısına tıkla; proje sayfasında soldaki **Projects** başlığının yanında, `+` düğmesinin solundaki yukarı ok yükleme simgesidir. JSON'u Langflow penceresine sürükleyip bırakmak da mümkündür.
2. **Settings → MCP Servers → Add MCP Server → HTTP/SSE** yolunu aç. Alternatif giriş, kanvasın solundaki **MCP → Add MCP Server** yoludur.
3. Name alanına `gmail-asistan`, URL alanına bu hesap için hazırlanmış gerçek adresi yaz. Headers bölümünde gereken `x-api-key` değerini bir Langflow Credential/global variable adı üzerinden bağla; gerçek anahtarı sunuma veya JSON'a koyma.
4. Akıştaki **Gmail MCP araçları** kartında kaydettiğin sunucuyu seç. **Actions** listesinde üç araç adını doğrula. Farklı/geniş bir liste geldiyse sağlayıcıdaki doğru kısıtlı yapılandırmayı seç.
5. **Tool Mode** ve **Toolset → Agent / Tools** bağlantısı bu dosyada hazırdır. Sıfırdan yaparken kayıtlı sunucuyu **MCP kenar çubuğundan** kanvasa sürükleyebilirsin. Agent kartında tool calling destekleyen modeli ve sağlayıcı kimlik bilgisini seç.

Arayüz adımları: [Langflow MCP client](https://docs.langflow.org/mcp-client), [akış içe aktarma](https://docs.langflow.org/concepts-flows-import).

## Playground'da iki küçük görev

**Önce bul:**

> AIWeekend-Demo etiketli okunmamış destek e-postalarından en fazla üç tanesini bul. Göndereni, konuyu ve mesaj kimliğini göster; henüz taslak oluşturma.

**Sonra bir mesajı seç:**

> Listedeki “Yazıcı bağlanmıyor” konulu mesajı oku. Gönderene marka/model ve gördüğü hata mesajını soran kısa bir cevap taslağı oluştur. Gönderme.

Model teknik bilgi eksikse çözüm uydurmamalı. Bu Gmail akışına RAG belgeleri bağlı değildir; kılavuzdan yanıt üretme, önceki RAG oturumunun ayrı işidir. Mesaj kimliği ve alıcı, gerçek araç çıktısından alınır. Birden fazla aynı konu varsa asistan seçim ister.

## Ekranda neyi kontrol ediyoruz?

- **Traces:** Arama hangi sorguyla yapıldı? Hangi mesaj kimliği okundu? Taslak aracının gerçek sonucu başarılı mı?
- **Gmail → Taslaklar:** Alıcı, konu ve metin doğru mu? Taslak gerçekten bu klasörde mi?
- **Sohbet yanıtı:** Asistan taslağı kaydettiğini ancak araç başarısı geldikten sonra söylemeli. Sohbette yazılan örnek metin tek başına Gmail'de taslak oluşturmaz.

Arama için Composio'nun belgelenmiş örnek alanları `query`, `max_results`, `include_payload` ve `verbose`; taslak için `recipient_email`, `subject`, `body` ve `is_html` alanlarıdır. Bağlantıdan gelen güncel araç şeması esas alınır. Okuma aracının parametreleri de kendi şemasından seçilir; bir sağlayıcının alanlarını başka Gmail MCP sunucusuna taşımayız. Kaynak: [Composio Gmail örneği](https://composio.dev/content/ship-gmail-integration-in-minutes).

## Doğrulama durumu

Akış, Langflow **1.13.3** yerel hazırlık ortamındaki standart bileşenlerden üretildi. Tool Mode dönüşümü gerçek bileşen API'sinde, grafik ve bağlantı tipleri `Graph.from_payload` ile denetlendi. JSON'un import ve geri okuma sonuçları [gmail-validation.json](gmail-validation.json) dosyasındadır.

**Gmail hesabına bağlanma, uzak MCP keşfi, model çağrısı veya gerçek taslak oluşturma bu hazırlık sırasında yapılmadı.** Sunumdaki e-postalar ve araç çıktıları eğitim simülasyonudur. Paylaşılan sitede canlı ders öncesi bu iki görevi test hesabıyla denemek gerekir. JSON içe aktarmak OAuth bağlantısını veya sağlayıcı hesabını oluşturmaz.
