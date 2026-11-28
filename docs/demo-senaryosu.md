# Ankaraofis Store — demo ve konuşma metni

## Tarayıcıda ürün desteği demosu

Bu senaryo, **Mustafa Kemal ALTUN** tarafından **Insider One Ankara ofisinde** verilecek **AI Weekend 201 — Unutmayan Ajan: RAG ve Hafıza** oturumu için hazırlandı. Uygulama [langflow.aiweekend.net](https://langflow.aiweekend.net) üzerindeki hesaplardan yapılır; katılımcı bilgisayarına kurulum yapmaz.

Buradaki hazır cevaplar kaynak sayfalarından hazırlanmış **örnek yanıtlardır**. Sunumda **“Örnek yanıt — canlı koşum değil”** etiketiyle gösterilir. Gerçek Langflow çalıştırmasında yanıt, kaynaklar ve kullanım/süre bilgisi o koşumdan alınır.

## Sahne hazırlığı

Eğitmen ders öncesinde ortak sunucuya giriş yapar, dört JSON’u içe aktarır ve model anahtarlarını ayarlar. WF kılavuzunu `01` içindeki **PDF Kaynağı → PDF dosyaları** alanından yükler, `ankaraofis_wf` bilgi tabanını oluşturup indeksler. Katılımcılar aynı yolu tarayıcıdan izler. PDF okuma ve parçalama akışın içinde yapılır; ayrıca CSV veya TXT hazırlamazlar.

Tarayıcıda veya tek TSX sunum içinde dört bölüm bulunur: **Sohbet**, **Bulunan kaynaklar**, **Modele giden context**, **Konuşma geçmişi**. İlk ekranda yalnızca sohbet ve kaynak kartı açıktır. Diğer ikisi anlatım ilerledikçe açılır.

Kaynak kartı, başlık ve kısa kanıtın yanında model, PDF sayfası ve resmî URL gösterir. Tıklayınca gerçekten ilgili sayfa açılır. Verilen sayfa numaraları aşağıdaki PDF sürümlerinde hem fiziksel sayfa hem basılı sayfadır:

| Kaynak | Sayfa sayısı | Bu senaryoda kullanılan sayfalar |
|---|---:|---|
| [Epson WF-4820 / WF-4830 serisi][wf] | 383 | 203, 204–205 |
| [Epson L6270 serisi][l6270] | 253 | 189, 192–193, 201 |
| [ASUS RT-AX88U][asus] | 139 | İsteğe bağlı 26–27; indeks kapsamı 1–116 |

Dosyalar toplam **775 fiziksel sayfa** içerir. ASUS’un Türkçe ana bölümünü kullanınca seçili kapsam **752 sayfa** olur. İlk demoda yalnız WF kılavuzu kullanılır. Parça sayısı PDF Kaynağı kartının **Belge özeti** çıktısından, context ölçümü ise ilgili akışın **Context Penceresi** çıktısından alınır.

## 1. Açılış: “Bunu önce bir müşteri gibi kullanalım”

**Sunucu:**

“Merhaba, ben Mustafa Kemal ALTUN. Bugün Ankaraofis Store’un destek asistanını kuracağız. Bütün çalışma tarayıcıda. Önce bitmiş deneyime bakalım; birazdan arkasındaki parçaları birlikte açacağız.”

“Mağazamızda yazıcılar, yönlendiriciler ve bunların uzun kılavuzları var. Müşterinin ise o anda tek bir derdi var.”

**Ekrana yazılan soru:**

> Epson WF-4830 kullanıyorum. Renkli mürekkep bitti ama siyah var. Bugün birkaç belge basabilir miyim?

**Örnek yanıt:**

> Kılavuza göre bazı ayarlarla geçici olarak siyah baskıya devam edebilirsiniz. Desteklenen bir kâğıt türü kullanın, siyah-beyaz/gri baskıyı seçin ve kenarlıksız baskıyı kapatın. Windows sürücüsünde durum izleme özelliğinin etkin olması da gerekiyor. Bu imkân yaklaşık beş günle sınırlı ve kullanım koşullarına bağlı; biten kartuşu kısa sürede değiştirin.  
> **Kaynak:** WF serisi kılavuzu, s. 203.

**Sunucu, kaynak kartını açarken:**

“Burada cevabın güzel yazılmış olması tek başına yeterli değil. Şu sayfaya bakıyoruz: gerçekten bu modelden mi söz ediyor, koşulları atlamış mı? Özellikle ‘geçici’ kısmı önemli. Müşteriye sınırsız kullanabileceğini söylememeliyiz.”

Kaynak PDF’de 203. sayfadaki ilgili bölümü gösterin. Hazır kartın yanında temsil rozeti görünür kalsın. Gerçek API çalışıyorsa cevap farklı cümlelerle gelebilir; kaynak ve koşulları inceleyin.

### Merakı artıran devam sorusu

**Aynı oturumda yazılan soru:**

> Windows’ta nereden ayarlıyorum?

**Örnek yanıt:**

> WF-4830 için yazıcı sürücüsünü açın. Ana sekmede kenarlıksız seçimini kaldırın; siyah baskıyla uyumlu kâğıdı ve gri baskıyı seçin. Yazdırmayı yeniden başlatınca çıkan pencerede siyah baskı seçeneğini kullanın. Kılavuz, önceki işin iptal edilip yeniden gönderilmesinin gerekebileceğini de açıklıyor.  
> **Kaynak:** WF serisi kılavuzu, s. 204–205; genel koşullar için s. 203.

**Sunucu:**

“İkinci soruda model adını tekrar yazmadım. ‘Nereden?’ derken neyi kastettiğimi konuşmadan çıkarabildiğimiz bir deneyim istiyoruz. Birazdan hem kılavuzdan sayfa bulmayı hem de bu devam sorusunu ayrı ayrı kuracağız.”

## 2. Geri sarma: “Cevap verilmeden önce masada ne vardı?”

**Sunucu:**

“Şimdi cevap kutusunu kapatıyorum. Soru aynı kalsın. Asistanın önüne ne koyduğumuzu görelim.”

Ekranda üç alanı sırayla açın:

1. **Soru:** Müşterinin az önce yazdığı metin.
2. **Gerekli geçmiş:** Kullanılan model ve önceki sorun.
3. **Kaynak parçaları:** Seçili modele ait, soruyla ilgili metinler ve sayfa bilgileri.

**Sunucu:**

“Context dediğimiz şey, bu cevap üretilirken modelin önünde bulunan içerik. Bir çalışma masası gibi düşünün. Raflarda yüzlerce sayfa durabilir; şu an masada hangi sayfaların açık olduğunu biz belirliyoruz.”

“RAG’in açılımındaki arama kısmı burada devreye giriyor. Önce soruyla ilgili metni buluyoruz. Sonra bu metni soruyla birlikte modele veriyoruz. Model bu kanıtlara dayanarak cevap yazıyor.”

### Tam PDF karşılaştırması

İki seçeneği gösterin: **Tüm seçili doküman metni** ve **Aramayla getirilen parçalar**. Altında şu ölçüm alanları bulunsun:

| Ölçüm | API çalışmadan önce görünen |
|---|---|
| İlgili doküman metni token’ı | Context Penceresi çıktısındaki kaynak metni ölçümü veya “henüz ölçülmedi” |
| Tüm istek giriş token’ı | “Gerçek API kullanımı henüz ölçülmedi” |
| Arama / model / toplam süre | “Gerçek koşum henüz yapılmadı” |
| Getirilen parça ve sayfa sayısı | Temsilde “örnek kanıt seçimi”; gerçek koşumda gerçek sayı |

**Sunucu:**

“Bu karşılaştırmada aynı soruyu, aynı modeli ve aynı konuşma geçmişini kullanacağız. Değiştirdiğimiz şey, dokümanın tamamını mı yoksa aramayla bulunan parçaları mı eklediğimiz. İndeksi ilk hazırlarken yapılan işi de ayrıca sayacağız.”

“Bazı modeller uzun metni alabilir. Bizim sorumuz, bu müşteri için gereken bilgiyi ne kadar isabetli ve hangi maliyetle önüne koyduğumuz. Bunun cevabını ölçüm verecek.”

`04` içindeki **PDF Kaynağı** kartına `01` için kullanılan PDF’nin aynısını yükleyin. **Tam metin → context** çıkışı seçili kapsamın tamamını taşır. `02` ise aynı bilgi tabanından bulunan parçaları gönderir. Ön araştırmada PyMuPDF ile alınmış token sayıları burada sabit değer olarak kullanılmaz; sunucudaki pypdf çıkarımı ve gerçek context yeniden ölçülür.

API testi yapılmadıysa burada hazır bir hız, maliyet veya başarı yüzdesi göstermeyin. Elle seçilmiş 203–205. sayfaları, gerçek arama çalışmış gibi top-k sonucu diye adlandırmayın.

## 3. Kılavuzdan parçaya, parçadan vektöre

**Sunucu, sayfa 203 üzerinde:**

“Bu sayfada birkaç ayrı iş var. Yazdırma koşulu başka, Windows adımları başka. Metni parçalarken bir uyarının yarısını arkada bırakmak istemiyoruz. Başlığı, ilgili adımları ve hangi modele ait olduğunu birlikte tutmaya çalışıyoruz.”

PDF Kaynağı kartının **Parçalar → indeks** çıktısını açın. Bir satırın metnini, modelini, kaynak kimliğini ve `pdf_page` alanını birlikte gösterin. Kaynak metni, yanıt için kanıttır; sistem talimatından ayrı tutulur.

### 3D sahne konuşması

**Sunucu:**

“Şimdi bu parçaları bir anlam haritasında düşünelim. Birbirine benzeyen konuların noktaları yakın dursun. Bu küçük uzayda yazdırma burada, kablosuz bağlantı biraz ileride.”

Soruyu **“Yazıcı yeni modemi görmüyor”** olarak değiştirin; sorgu işaretçisinin komşularını gösterin. Ardından ilk mürekkep sorusuna dönün. Her seçilen noktanın metni sağda açılsın.

“Vektör, bu eşleştirme için metni sayılarla temsil etme yolu. Ekrandaki üç boyut, fikri görünür kılmak için hazırlanmış bir gösterim. Gerçekte daha fazla boyut olabilir. Ve yakın olması, o metnin bu cihaz için doğru olduğu anlamına gelmez. Şimdi model filtresini açalım.”

3D öğretim görünümünde model filtresi kapalıyken benzer bir L6270 parçası görünürse, kartuş ve tanklı model ayrımını tartışın. Filtre açıldığında WF ailesindeki kanıtlar kalır. Bu hareket **“Temsili koordinatlar / örnek arama görünümü”** etiketi taşır. Langflow akışında kaynak kapsamı, ayrı WF bilgi tabanı seçilerek belirlenir; otomatik ürün yönlendirmesi varmış gibi gösterilmez.

## 4. Langflow’da aynı hikâyeyi izlemek

Ortak sunucudaki `01` akışını açın: **PDF Kaynağı → Parçalar → Knowledge**. PDF kartı sayfa ve parça hazırlığını, Knowledge kartı embedding ve indekslemeyi yapar. Sonra `02` akışına geçin: **soru → arama → context → model → cevap**.

**Sunucu:**

“PDF’yi şu karta yüklüyoruz. Sunucu sayfaları okuyup parçalara ayırıyor. Bilgi tabanını bir kez doldurduktan sonra müşteri sorularına geçebiliriz. PDF değiştiğinde buraya tekrar döneriz.”

“Şu bağlantıda ne taşındığına bakalım. Yalnızca bir metin yok; model ve sayfa bilgisi de geliyor. Ekranda gösterdiğimiz kaynak kartını bu bilgiyle kuruyoruz.”

Gerçek canvas ekran görüntülerinde en fazla dört numaralı ok kullanın. Düğümlerin üzerindeki çıktıları incelerken gerçek çalıştırma yoksa “oluşturulan akışın yapısı” deyin. UI ekran görüntüsünü, başarıyla tamamlanmış model çağrısı olarak sunmayın.

## 5. Hafıza: L6270 ve yeni modem

Bu bölümden önce L6270 PDF’sini `01` akışında ayrı bir `ankaraofis_l6270` bilgi tabanına ekleyin. `03` içinde bu tabanı seçip **yeni bir oturum** açın.

**Ekrana yazılan soru:**

> Epson L6270 kullanıyorum. Modemi değiştirdim; yazıcı artık kablosuz bağlanmıyor. Nereden başlayayım?

**Örnek yanıt:**

> Yönlendirici değişince yazıcının ağ bağlantısını yeniden ayarlamak gerekiyor. Kontrol panelindeki Wi-Fi kurulum sihirbazından yeni ağ adını seçip parolasını girerek kurulumu tamamlayabilirsiniz. Bilgisayardan kurulum için kılavuz Epson’un kurulum aracını da öneriyor. Bağlantı yine kurulmazsa bağlantı raporu almak sonraki kontrol adımı olabilir.  
> **Kaynak:** L6270 kılavuzu, s. 189 ve 192–193.

**Aynı oturumda devam sorusu:**

> Peki raporu nereden çıkaracağım?

**Sunucu, arama metnini açarken:**

“Tek başına ‘raporu’ çok belirsiz. Önceki konuşmadan L6270’nin ağ bağlantı raporunu kastettiğini anlıyoruz. Aramaya gönderilecek soruyu bu bilgiyle açık hale getirebiliriz.”

**Temsili, bağımsız arama sorusu:**

> Epson L6270 yazıcının kontrol panelinden ağ bağlantısı raporu nasıl yazdırılır?

Bu metin gerçek bir sorgu yeniden yazma bileşeninden gelmediyse **“Örnek yeniden yazılmış soru”** etiketi taşısın.

**Örnek yanıt:**

> L6270’de Ayarlar → Genel Ayarlar → Ağ Ayarları → Bağlantı Kontrolü yolunu izleyin. Kontrol başladıktan sonra Kontrol Raporu Yazdır seçeneğini kullanın.  
> **Kaynak:** L6270 kılavuzu, s. 201.

**Sunucu:**

“Hafıza bize konuşulan cihazı ve sorunu getirdi. RAG ise işlemin kılavuzdaki açıklamasını getirdi. Kaynak rafı ile görüşme notu birlikte işe yaradı.”

## 6. Slack: sentetik thread’lerle oturum ayrımı

Bu bölüm **gerçek Slack bağlantısı değildir**. Eğitim için hazırlanmış mesaj dizileri kullanılır; gerçek bir kanala mesaj gönderilmez. Ekranda **“Sentetik Slack örneği”** etiketi bulunur.

Gerçek bir entegrasyonda çalışma alanı, kanal ve ana thread kimliği birlikte ayrı bir konuşma oturumuna eşlenir. Yalnızca kanal adını oturum anahtarı yapmak, aynı kanaldaki farklı konuşmaları karıştırır. Aşağıdaki UUID’ler demo girdilerinden üretilmiş sentetik oturum kimlikleridir:

| Sentetik thread | Oturum UUID’si | Beklenen konuşma bilgisi |
|---|---|---|
| `#destek / wf4830` | `8fb0a522-da84-518f-b917-a5494b5d2c32` | WF-4830, renkli mürekkebin bitmesi, Windows devam sorusu |
| `#destek / l6270` | `b80cf373-0e2a-5f0d-b864-14984fc96992` | L6270, modem değişimi, bağlantı raporu |
| `#destek / yeni-konusma` | `aab2f99a-ad0e-5749-8e35-8292cd5ab474` | Geçmiş yok |

UUID’ler `uuid5(NAMESPACE_URL, "ankaraofis-demo://workspace-egitim/channel-destek/thread-<ad>")` kuralıyla üretildi; adlar sırasıyla `wf4830`, `l6270` ve `fresh`. Bu UUID’ler Slack’in gerçek `thread_ts` değerleri değildir. Canlı uygulama, gerçek kimliklerle kendi güvenli eşlemesini yapmalıdır.

**Sunucu:**

“Aynı kanalda iki kişi yazıyor. Birinin yazıcısı WF-4830, diğerinin L6270. Konuşma notlarının yanlış müşteriye geçmesini istemiyoruz. Bu yüzden her thread’in ayrı görüşmesi var.”

İlk thread’de **“Windows’ta nereden?”** sorusunun ilgili geçmişle eşleştiğini gösterin. Ardından boş thread’de aynı soruyu sorun.

**Boş thread için beklenen yanıt:**

> Hangi cihazı ve hangi ayarı kastediyorsunuz? Modeli ve yapmak istediğiniz işlemi yazarsanız ilgili kılavuzdan kontrol edebilirim.

Bu kontrol gerçek sistemde çalıştırılmadıysa durumunu **“Beklenen davranış; henüz test edilmedi”** olarak gösterin.

## 7. “Bilmiyorum” kontrolü ve kısa değerlendirme

**Ekrana yazılan soru:**

> Ankaraofis Store’daki 12345 numaralı siparişim bugün gelir mi?

**Beklenen yanıt:**

> Bu kaynaklarda siparişinize ait teslimat veya takip bilgisi bulunmuyor. Kılavuzlardan teslimat tarihi çıkaramam. Sipariş takip kaydının kontrol edilmesi gerekiyor.

**Sunucu:**

“Kılavuz, cihazı anlatıyor. Siparişin bugün nerede olduğunu bilmesi için başka bir veri bağlantısı lazım. Akıcı bir tarih uydurmasını başarı saymıyoruz.”

| Kontrol | Kanıt / beklenen | Mevcut durum |
|---|---|---|
| WF-4830 sorusuna doğru kaynak | WF s. 203; geçicilik ve koşullar korunur | Kaynak doğrulandı; LLM koşumu yapılmadı |
| Windows devam sorusu | Aynı oturum; WF s. 204–205 | Kaynak doğrulandı; hafıza akışı test edilmedi |
| L6270 yeni modem | L6270 s. 189, 192–193 | Kaynak doğrulandı; LLM koşumu yapılmadı |
| “Raporu” devam sorusu | L6270 s. 201; ağ bağlantısı anlamı | Kaynak doğrulandı; sorgu dönüşümü test edilmedi |
| Yeni Slack thread’i | Önceki müşterinin bilgisi gelmez | Beklenen davranış; test edilmedi |
| Sipariş sorusu | Kılavuzda bulunmadığı belirtilir | Beklenen davranış; test edilmedi |

## Kapanış

**Sunucu:**

“İlk soruya döndüğümüzde artık kutunun içinde neler olduğunu görüyoruz: soruyu aldık, ilgili metni bulduk, kaynağıyla beraber modelin önüne koyduk. Devam sorusunda da aynı konuşmanın notlarını kullandık.”

“Şimdi sizin deneyeceğiniz şey küçük: tarayıcıdaki akışınızda getirilen parça sayısını değiştirin. Önce bulunan metni okuyun, sonra cevaba bakın. Sorun varsa hangi aşamada başladığını böyle görebilirsiniz.”

[wf]: https://download4.epson.biz/sec_pubs/wf-4820_series/useg/tr/manual.pdf?CNW=&EXE=&LGW=&OSV=&VER=&pageid=&tab=
[l6270]: https://download4.epson.biz/sec_pubs/l6270_series/useg/tr/manual.pdf
[asus]: https://dlcdnets.asus.com/pub/ASUS/wireless/RT-AX88U/TR15856_RT-AX88U_UM_V4_WEB.pdf?model=RT-AX88U
