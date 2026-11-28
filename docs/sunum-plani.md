# Unutmayan Ajan: RAG ve Hafıza

## Önerilen revizyon planı — 60 dakika

**Eğitmen:** Mustafa Kemal ALTUN  
**Etkinlik:** AI Weekend 201  
**Mekân:** Insider One Ankara ofisi  
**Örnek ürün:** Ankaraofis Store destek asistanı

Bu belge, ürün kılavuzlarına dayanan senaryo için **önerilen TSX revizyon planıdır**. Mevcut sunumun tema, tipografi ve etkileşim dili korunur. Katılımcılar [langflow.aiweekend.net](https://langflow.aiweekend.net) adresindeki hesaplarından çalışır; uygulama için bilgisayara kurulum yapılmaz.

Ankaraofis Store eğitim için oluşturulmuş hayalî bir mağazadır. Epson ve ASUS adları, kullanılan gerçek ürün kılavuzlarının kaynak ve model bilgilerini belirtir.

**Gösterim durumu:** Kaynak PDF’ler ve belirtilen sayfalar incelendi. Hazır cevaplar **“Örnek yanıt — canlı koşum değil”** etiketi taşır. Gerçek yanıt, bulunan parçalar ve süreler ortak sunucuda çalıştırıldığında kaydedilir; teknik kontrol kapsamı [doğrulama notunda](langflow-dogrulama.md) bulunur.

## Ders öncesi tarayıcı hazırlığı

Katılımcı hesabını açar, dört JSON’u **Upload a flow** ile yükler, resmî WF PDF’sini indirip `01` içindeki **PDF Kaynağı → PDF dosyaları** alanından seçer. Model anahtarı ve `ankaraofis_wf` bilgi tabanı Langflow ayarlarında oluşturulur. PDF’yi sayfalara ve parçalara ayıran bileşen akışın içinde hazırdır; CSV/TXT üretme adımı yoktur. Ayrıntılı adımlar [README](../README.md) içinde.

## Sahnedeki ana fikir

Önce bir müşterinin işini çözen bitmiş deneyimi gösteriyoruz. Sonra “Bu cevap nereden geldi?” diye sorup sistemi birlikte açıyoruz. İzleyici, her yeni kavramın az önce gördüğü deneyimde hangi işi yaptığını anlıyor.

Tekrarlanan günlük hayat benzetmesi:

- **Bilgi kaynağı:** Mağazadaki kılavuz rafı.
- **Arama:** Soruyla ilgili sayfayı bulmak.
- **Context:** Cevap verecek kişinin önüne o anda açtığımız sayfalar, sorunun kendisi ve gerekli konuşma geçmişi.
- **Hafıza:** Müşterinin hangi cihazı kullandığını ve konuşmanın hangi noktada olduğunu hatırlatan görüşme notu.

RAG ile modelin ağırlıklarını yeniden eğitmiyoruz. İhtiyaç duyduğu kanıtı cevap üretmeden önce getiriyoruz. Konuşma hafızası da ayrıca yönetiliyor: kılavuz arşivi ile bir müşterinin görüşmesi farklı bilgi kaynaklarıdır.

## Kaynak seti ve kapsam

| Kaynak | Fiziksel PDF sayfası | Önerilen indeks kapsamı | Sahnede kullanılacak kanıt |
|---|---:|---|---|
| [Epson L6270 serisi Türkçe kılavuz][l6270] | 253 | 1–253 | Yönlendirici değişimi: 189, 192–193. Bağlantı raporu: 201. |
| [Epson WF-4820 / WF-4830 serisi Türkçe kılavuz][wf] | 383 | 1–383 | Geçici siyah baskı: 203. Windows adımları: 204–205. |
| [ASUS RT-AX88U Türkçe kılavuz][asus] | 139 | Türkçe ana bölüm: 1–116 | İsteğe bağlı üçüncü ürün: misafir ağı, 26–27. |
| **Toplam** | **775** | **752 fiziksel sayfa kapsamı** | Üç resmî üretici PDF’si |

PDF’lerin toplam boyutunu **775 sayfa**, seçili indeks kapsamını **752 sayfa** diye gösterin. İndekse alınan parça sayısı ayrı bir ölçüdür; sayfa sayısından türetilmez. Boş sayfaların elenmesi ve parçalama ayarı bu sayıyı değiştirir. Yukarıdaki demo sayfalarında PDF sayacı ile basılı sayfa numarası eşleşmektedir.

Kılavuz sürümü, model ailesi, kaynak URL’si, fiziksel sayfa ve basılı sayfa metaveri olarak tutulmalı. Bir modelin talimatı diğer yazıcıya aktarılmamalı. ASUS kılavuzundaki mevcut sürüm menüleri, sahnedeki cihazın güncel yazılımıyla farklılık gösterebilir; cevap hangi kılavuza dayandığını söylemeli.

## 15 ekranlık akış

Süreler toplam **60 dakika**. Ana demo için üç bölüm yeterli: açılış, sistemi kurma, hafıza ile devam etme. Diğer etkileşimler bu bölümleri destekler.

| Ekran | Zaman | Başlık ve sahnedeki amaç | Ekranda görülen / izleyicinin yaptığı |
|---:|---|---|---|
| 1 | 00:00–05:00 | **“Renkli mürekkep bitti. Siyah basabilir miyim?”** Bitmiş destek deneyimini göster. | Ankaraofis Store sohbeti, WF-4830 sorusu, kaynak sayfası 203. “Windows’ta nereden?” devamında 204–205. Hazır çıktıda temsil rozeti. |
| 2 | 05:00–08:00 | **Cevabı biraz geri saralım.** İzleyicinin merakını somut sorulara çevir. | Üç tıklanabilir soru: “Nereden bildi?”, “Neyi okudu?”, “Windows sorusunu nasıl anladı?” Her birinin karşılığı ileride açılır. |
| 3 | 08:00–12:00 | **Bu mağazanın kılavuz rafı var.** RAG’in niçin gerektiğini açıkla. | “Genel bilgiyle yanıt”, “tüm metni ekle”, “ilgili parçayı getir” seçenekleri. Belirli kılavuz kanıtı olmayan cevabın belirsizliğini göster. |
| 4 | 12:00–15:00 | **Gerçekte neyi okuyoruz?** Veri setini görünür kıl. | Üç üretici PDF’si, 775 toplam / 752 kapsam sayacı, kaynak ve sürüm kartları. İlk demo için seçilen WF bilgi tabanı gösterilir. |
| 5 | 15:00–19:00 | **Context: şu an masada ne var?** Pencereyi günlük dille anlat. | Soru, talimat, son konuşma, getirilen parçalar ve cevap için ayrılan alan. Tam metin/RAG anahtarı; ölçülmemiş değerlerde “henüz ölçülmedi”. |
| 6 | 19:00–23:00 | **Kitabı parçalayalım, anlamı koparmayalım.** Chunk ve overlap kavramlarını tanıt. | Gerçek bir sayfanın bölümlere ayrılması. Başlık, adımlar ve uyarı birlikte kalır; model ve sayfa etiketi her parçayla taşınır. |
| 7 | 23:00–30:00 | **Kelimelerden anlam haritasına.** Vektörü güçlü 3D etkileşimle anlat. | Döndürülebilen nokta bulutu; soru işaretçisi; yazdırma, bağlantı ve ağ kümeleri. Soru değiştikçe komşular ve seçili metin kartları değişir. |
| 8 | 30:00–35:00 | **Yakındaki metin ne kadar ilgili?** Arama kalitesini incele. | WF-4830 ve L6270 parçaları 3D öğretim görünümünde yan yana. Langflow’da seçilen bilgi tabanı kaynak kapsamını belirler; top-k değiştirilip dönen metinler okunur. Benzerlik değeri “doğruluk yüzdesi” değildir. |
| 9 | 35:00–39:00 | **Cevaptan önce kanıtı görelim.** Context birleştirmeyi görünür kıl. | Arama sonucu, modele gidecek gerçek metin ve kaynak işaretleri. “Kılavuzda yoksa ne yap?” talimatı; model çağrısından önce kontrol. |
| 10 | 39:00–44:00 | **Langflow’da bu bağlantılar ne yapıyor?** Parçaları çalışan akışa bağla. | Ortak sunucudaki PDF Kaynağı → Parçalar → Knowledge yolu açılır; soru-cevap akışı ayrı gösterilir. Gerçek canvas görüntülerine numaralı oklar eklenir; çizim kullanılıyorsa “akış şeması” etiketi bulunur. |
| 11 | 44:00–49:00 | **“Peki raporu nereden çıkaracağım?”** Hafızayı işleve bağla. | L6270 modem değişimi sorusu: 189, 192–193. Ardından kısa devam sorusu: 201. Önceki model/sorun bilgisinin bağımsız arama sorusuna dönüşmesi. |
| 12 | 49:00–52:00 | **Slack’te iki konuşma, iki ayrı hafıza.** Oturum sınırını göster. | Sentetik `#destek` thread’leri ve ayrı UUID’ler. WF-4830 konuşması L6270 thread’ine taşınmaz; boş thread’de eksik bilgi sorulur. |
| 13 | 52:00–56:00 | **İyi cevap yalnızca akıcı cevap değildir.** Küçük değerlendirme yap. | Doğru model, doğru sayfa, koşulların korunması, kaynakta olmayan soruda durma ve thread ayrımı. API öncesinde durum “çalıştırılmadı”. |
| 14 | 56:00–59:00 | **Sıra sizde.** Tek değişkenle deney yap. | Katılımcı tarayıcıdaki `02` akışında top-k değerini değiştirir; önce bulunan parçaları inceler. API erişimi yoksa aynı egzersiz kaynak kartlarıyla yapılır. |
| 15 | 59:00–60:00 | **Şimdi ilk cevaba yeniden bakalım.** Açılıştaki üç soruyu kapat. | Kaynak → ilgili parça → context → cevap; ayrı tarafta görüşme hafızası. Repo ve yeniden çalıştırma adımı. |

## Korunacak ve geliştirilecek 3D vektör bölümü

Mevcut sunumdaki vektör etkileşimini koruyun. Three.js ortamda hazırsa onu kullanın; tek TSX’e eklenebilirlik ağır bağımlılıklar yüzünden bozuluyorsa SVG/CSS veya canvas ile aynı etkileşimi sağlayın. Önemli olan, dönen bir dekor yerine seçilen noktanın hangi metin parçası olduğunu göstermek.

İlk aşamada üç anlaşılır konu kümesi gösterin: baskı, bağlantı ve ağ. “Yazıcıyı yeni modeme bağlayamıyorum” sorusu bağlantı metinlerinin yanına gelsin. Ardından “Renkli kartuş bitti” sorusuyla komşular değişsin. Bir noktaya tıklandığında metin, model ve sayfa açılsın. İki farklı modelin benzer terimler taşıyan parçalarının yakın olabileceğini özellikle gösterin; bunun için model filtresine ihtiyaç var.

Ekrandaki etiket sürekli görünür olmalı:

> Öğretim için 3D görünüm. Gerçek embedding daha fazla boyut içerebilir; bu görünüm tüm uzaklıkları birebir korumaz.

Noktaların koordinatları elle hazırlanmışsa **“Temsili koordinatlar”** yazın. Gerçek embedding üzerinde boyut indirgeme uygulanırsa kullanılan yöntemi belirtin. Gerçek embedding boyutlarına “iade ekseni”, “baskı ekseni” gibi kesin anlamlar atamayın. Yakınlık, arama için bir sinyaldir; doğru cevabın kanıtı metnin kendisidir.

## Tam PDF ile RAG’i adil karşılaştırma

Sahnede şu iddiayı kurabiliriz: “Her soruda aynı uzun arşivin tamamını göndermek yerine, bu soru için bulunan parçaları göndermeyi deniyoruz.” Context penceresi modele bağlı olduğu için “bu PDF hiçbir modele sığmaz” demeyin. Arama da zaman alır; RAG’in her koşulda daha hızlı veya daha doğru olduğu sonucunu ölçmeden yazmayın.

`01` ve `04` içindeki **PDF Kaynağı** kartlarına aynı PDF yüklenir. `01`, **Parçalar → indeks** çıkışını; `04`, **Tam metin → context** çıkışını kullanır. Metin aynı sunucu bileşeninden geldiği için ayrı bir dosya hazırlama adımı gerekmez. Karşılaştırmayı şu koşullarla çalıştırın:

| Sabit tutulacak | Nasıl uygulanacak? |
|---|---|
| Soru ve konuşma geçmişi | Aynı kullanıcı sorusu ve aynı önceki mesajlar kullanılır. |
| Model ve üretim ayarları | Aynı model, sistem talimatı, çıktı sınırı ve desteklenen üretim ayarları kullanılır. |
| Kaynak kapsamı | Örneğin iki tarafta da WF kılavuzu. Bir tarafta tüm ürünler, diğerinde yalnızca WF filtresi varsa bu ek değişiklik ayrıca açıklanır. |
| Metin çıkarımı | İki tarafta aynı PDF’den aynı yöntemle çıkarılmış metin kullanılır. Ham PDF yüklemesinin görsel işleme maliyetiyle düz metin token’ı karıştırılmaz. |
| Sayım sınırı | Doküman metni token’ı ile tüm API isteğinin giriş token’ı ayrı alanlarda gösterilir. |
| Maliyet sınırı | İndeks oluşturma/embedding maliyeti, soru başına arama ve üretim maliyetinden ayrı tutulur. |

Gerçek koşumdan sonra sağlayıcının kullanım bilgisini kaydedin: giriş, varsa önbellek bilgisi ve çıkış token’ları. Arama süresini, model süresini ve toplam süreyi ayrı ölçün. Tek bir koşumdan genel hız sonucu çıkarmayın. Tam metin istek sınırını aşarsa bunu açık sonuç olarak gösterin; metni sessizce kesmeyin.

Ön araştırmada **PyMuPDF** ile çıkarılan metinler `cl100k_base` ile sayıldı: üç dosyanın tamamı **415.443**, seçili ASUS 1–116 kapsamıyla toplam **406.317** metin token’ı. Bunlar araştırma ölçümleridir. Akıştaki **PDF Kaynağı**, sunucuda **pypdf** kullanır; metin çıkarımı farklı olabileceği için derste **Belge özeti** ve **Context Penceresi → Ölçüm** çıktılarındaki güncel sayılar gösterilir. Kaynak metni token’ı, sağlayıcının toplam girdi kullanımı değildir.

## Gerçek Langflow ekran görüntüsü planı

API çalışmasa da gerçek canvas görüntüsü, kurulmuş akışı gösterebilir. Görüntünün yanına hangi doğrulamanın yapıldığını ekleyin: **“Canvas görünümü doğrulandı; LLM yanıtı çalıştırılmadı.”** Tuvalde bir akışın bulunması, sorgunun başarılı çalıştığını kanıtlamaz.

Üç görüntü yeterlidir:

1. **Hazırlama:** PDF Kaynağı → Parçalar → Knowledge. Oklar özellikle sayfa/model bilgisinin taşındığı yere gider; embedding ve indeksleme Knowledge içinde açıklanır.
2. **Soru-cevap:** soru → ilgili parçaları bulma → context → model → cevap. İlk açılış cevabının arkasındaki yol vurgulanır.
3. **Hafıza:** oturum kimliği → geçmiş → açık arama sorusu → cevap → geçmişe ekleme. Slack thread sınırı ayrı renkle işaretlenir.

Görüntülerde oklar mevcut düğümleri kapatmamalı; 1–4 arasında kısa açıklama yeterli. API anahtarı, erişim belirteci veya gerçek kullanıcı mesajları görünmemeli. Ekran görüntüsü alınamıyorsa aynı yerleşimi “Langflow ekran görüntüsü” diye sunmayın; plan veya şema olarak adlandırın.

## Canlıya geçiş için tamamlanması gerekenler

Canlı sunumdan önce ortak sunucuda PDF yükleme, indeksleme ve üç demo sorusu denenir; cevaplar kaynak sayfalarıyla karşılaştırılır. Gerçek sonuçlar kaydedildiğinde ilgili gösterim örnek yanıt etiketinden canlı sonuç etiketine geçirilir.

Sunum dosyasında hiçbir bölüm zorunlu olarak uzaktaki bir servise bağlı kalmamalı. Önceden hazırlanmış kaynak kartlarıyla ders anlatılabilir; bu durumda gösterimin temsil olduğu görünür kalır. Ayrıntılı sahne metni için [demo-senaryosu.md](demo-senaryosu.md) kullanılabilir.

[l6270]: https://download4.epson.biz/sec_pubs/l6270_series/useg/tr/manual.pdf
[wf]: https://download4.epson.biz/sec_pubs/wf-4820_series/useg/tr/manual.pdf?CNW=&EXE=&LGW=&OSV=&VER=&pageid=&tab=
[asus]: https://dlcdnets.asus.com/pub/ASUS/wireless/RT-AX88U/TR15856_RT-AX88U_UM_V4_WEB.pdf?model=RT-AX88U
