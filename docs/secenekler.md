# Örnek için üç yön

Ürün kılavuzlarının sayfaları ve seçilebilir metni kontrol edildi. Bu repo, aşağıdaki ilk seçeneği [langflow.aiweekend.net](https://langflow.aiweekend.net) üzerinde denemek için hazırlandı: hesap aç, JSON’ları içe aktar, resmî PDF’yi yükle ve çalıştır. Katılımcının bilgisayarına kurulum yapılmaz.

## A · Ankaraofis Store ürün desteği — önerilen

Mağaza yazıcı ve ofis ağ ekipmanı satıyor. Destek asistanı üreticinin uzun kılavuzundan yanıt buluyor. Müşteri marka ve model söylüyor; asistan kaynağın sayfasıyla cevaplıyor. Konuşma ilerlediğinde model adını tekrar yazmak gerekmiyor.

**Kaynaklar:** Epson L6270 ailesi 253 sayfa + Epson WF-4830/4820 ailesi 383 sayfa. İstenirse ASUS RT-AX88U 139 sayfa üçüncü ürün kategorisi. Resmî adresler [kaynak manifestinde](../data/sources.json).

**Neden güçlü:** Sorular gündelik, cevaplar belirli modele bağlı, sayfa kanıtı açılabilir. Benzer ürünlerin kılavuzları, ürün kapsamı ve kaynak doğrulaması konusunu da öğretir. İzleyici sadece “PDF ile sohbet” görmez; hangi metnin cevap için kullanıldığını görür.

**Açılış:** “Renkli mürekkep bitti; siyah baskı alabilir miyim?” Devamında “Windows’ta nereden?” Aynı örnek RAG, context ve konuşma hafızasını bir arada anlatır. Hazır sahne metni [demo-senaryosu.md](demo-senaryosu.md) içinde.

## B · Slack üzerinden mağaza operasyon asistanı

Asistan müşteriye değil, Ankaraofis Store ekibine yardım eder. `#operasyon` kanalında ürün sayfası hazırlama, stok takibi veya raporlardan bilgi bulma soruları sorulur.

| Resmî kaynak | Sayfa | Uygun kullanım |
|---|---:|---|
| [Esnaf ve Sanatkârlar Özelinde E-Ticaret Kılavuzu, 2022][guide] | 102 | “Kampanyada stokta olmayan ürünleri satmamak için neyi takip edelim?” |
| [Türkiye’de E-Ticaretin Görünümü Raporu 2025, Mayıs 2026][report] | 158 | “Rapora göre en çok kargo alan ilçe hangisi?” |

Toplam 260 sayfa. Bu set iş dünyasına yakın ve Slack anlatımına çok uygun. Ürün desteğine göre daha fazla rapor/operasyon hissi verir. 2022 kılavuzu güncel hukuk veya güncel istatistik kaynağı gibi kullanılmaz; operasyon bölümleri seçilir. 2025 raporu ulusal verilerdir, mağazanın kendi sipariş kayıtları değildir. Şekil/tablo çıkarımı ilk demoda dikkat dağıtabileceğinden metinle yanıtlanabilen bir soru seçilir.

Bu alternatifin PDF ve soru hedefleri araştırıldı; mevcut dört JSON içindeki metinler ürün desteğine göre hazırlandı. B seçilirse promptlar, metadata ve değerlendirme soruları operasyon senaryosuna uyarlanır.

## C · Ürün desteği + mağazanın kısa iç notları

Ana kaynaklar A’daki gerçek kılavuzlar olur. Bunlara açıkça **sentetik eğitim verisi** olarak etiketlenmiş kısa mağaza yönergeleri ve Slack thread örnekleri eklenir.

Bu kurgu “üretici ürünü anlatır, mağaza kendi sürecini anlatır, görüşme hafızası müşterinin ne söylediğini tutar” ayrımını çok iyi gösterir. Ancak ilk 60 dakikada kaynak türleri ve çakışan bilgiler anlatımı kalabalıklaştırabilir. Ana derste A, son 5 dakikada C’nin bir örneği daha dengeli bir yol.

## Sunumu nasıl dönüştüreceğiz?

Tek TSX formatı, mevcut krem/siyah/turuncu tema ve 3D vektör etkileşimi korunur. Kurgusal iade süreleri etrafındaki ana hikâye gerçek PDF sorularıyla değiştirilir. Kaynak kartları resmî bağlantı, sürüm, model ve sayfa gösterir. Context paneli hem tam metin ölçümünü hem gerçekten getirilen parçaları gösterir. Uygulama bölümünde katılımcı doğrudan ortak sunucudaki **PDF Kaynağı** kartına dosyasını yükler; sayfalama ve parçalama sunucuda yapılır.

Ortak sunucudaki gerçek Langflow ekran görüntülerine numaralı oklar eklenir. Henüz alınmamış görüntüler yerine çizim kullanılırsa “akış şeması” etiketi bulunur. Gerçek yanıtlar ve ölçümler sunucudaki koşumdan sonra sunuma taşınır; gerçekleştirilen kontroller [doğrulama notunda](langflow-dogrulama.md) yer alır.

[guide]: https://ticaret.gov.tr/data/633bf51813b876b344b0fdac/Esnaf%20ve%20Sanatkarlar%20%C3%96zelinde%20E-Ticaret%20K%C4%B1lavuzu.pdf
[report]: https://ticaret.gov.tr/data/6a02f2c7269de183c0b98bc4/T%C3%BCrkiye%27de%20E-Ticaretin%20G%C3%B6r%C3%BCn%C3%BCm%C3%BC%20Raporu%202025.pdf
