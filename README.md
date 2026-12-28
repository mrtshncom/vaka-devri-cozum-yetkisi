# Vaka devri ve kurumsal telafi eğilimi: CFPB şikâyet kayıtlarıyla yeniden üretim paketi

Bu depo, "Dijital şikâyet yönetiminde vaka devri ve kurumsal telafi eğilimi" başlıklı çalışmanın analiz kodlarını, ara çıktılarını, literatür tarama kayıtlarını ve gelecek araştırma için önerilen senaryo deneyinin güç simülasyonunu içerir.

Veri, ABD Tüketici Finansal Koruma Bürosunun (CFPB) kamuya açık şikâyet veri tabanıdır. Veri dosyası boyutu nedeniyle depoda yer almaz. Dosya CFPB'nin resmî sayfasından indirilir: https://www.consumerfinance.gov/data-research/consumer-complaints/ (çalışmada kullanılan sürüm 26 Kasım 2026 tarihinde indirilmiştir, SHA-256 özeti `cikti/zip_sha256.txt` dosyasındadır).

## Kurulum

Python 3.13.18 ile sınanmıştır. Analizde kullanılan paket sürümlerinin tam listesi `ortam.txt` dosyasındadır.

```bash
python -m pip install -r gereksinimler.txt
```

## Çalıştırma

1. `complaints.csv.zip` dosyasını indirip `veri/` klasörüne koyun.
2. Bütün adımları sırayla çalıştırın:

```bash
bash calistir.sh            # veri ve analiz adımları
bash calistir.sh --literatur  # ek olarak literatür taramasını ve kaynak indirmeyi yeniden çalıştırır
bash calistir.sh --ek         # yalnızca sonradan eklenen kaynakları (literatur/ek_doi.txt) indirir
```

Betikler sırayla çalıştırılmalıdır. 16 GB bellekli bir bilgisayarda sınanmıştır. En yüksek bellek kullanımı `04` adımında yaklaşık 11 GB, `06` adımında 10 GB, `07` adımında 8 GB'dir.

Ağ erişimi gereken adımlar: `01` (CFPB arayüzü, yaklaşık bir saat sürer ve kesilirse kaldığı yerden devam eder), `03`, `03b`, `05` (Crossref ve OpenAlex) ve `10` (Crossref). Literatür adımları yeniden çalıştırıldığında arama motorlarının o günkü sonuçlarını indirir. Çalışmadaki tarama kayıtları 26 Kasım 2026 tarihlidir, 27 Aralık 2026 tarihli hedefli sorguyla eklenen beş kaynak `literatur/ek_doi.txt` dosyasında listelenmiştir.

## Betikler

| Betik | İşlev | Çıktı |
|---|---|---|
| `analiz/parquet_yap.py` | Zip dosyasını değiştirmeden okur, Parquet biçimine çevirir, SHA-256 özetini yazar | `veri/complaints.parquet`, `cikti/zip_sha256.txt` |
| `analiz/01_gerceklik_api.py` | Toplam ve aylık kayıt sayılarını ve rastgele 2.000 kaydın 14 değişkenini CFPB arayüzüyle karşılaştırır | `cikti/gerceklik_api_<tarih>.json` (26 Kasım 2026 anlık görüntüsü `cikti/gerceklik_api_2026-11-26.json`) |
| `analiz/02_gerceklik_ic.py` | İç tutarlılık ve doğal kayıt izi testleri (sentetik veri sınaması) | `cikti/gerceklik_ic.json` |
| `analiz/02b_yillik_sayim.py` | Yıllara göre kayıt sayısı ve kredi sicili payı | `cikti/yillik_sayim.json` |
| `analiz/03_literatur_tarama.py` | Crossref taraması (17 sorgu, her sorguda ilk 100 kayıt) | `literatur/ham/`, `literatur/sorgular.csv` |
| `analiz/03b_openalex_bulma.py` | OpenAlex ile ek aday bulma (doğrulama Crossref ile yapılır) | `literatur/openalex_bulma.json` |
| `analiz/04_veri_hazirla.py` | Analiz örneklemini ve değişkenleri kurar. Önceki yıl telafi oranı şikâyetin alındığı takvim yılına göre hesaplanır ve 2018-2026 şikâyetleri için tanımlıdır | `veri/analiz.parquet`, `cikti/orneklem_akisi.json` |
| `analiz/05_kaynak_indir.py` | Aday kaynakların Crossref kayıtlarını ve özetlerini indirir. Mevcut özetin üstüne yazmaz. OpenAlex'e erişilemezse özet `alinamadi` olarak işaretlenir | `literatur/crossref/`, `literatur/ozet/` |
| `analiz/06_analiz.py` | Betimsel tablolar, şirket × yıl sabitli doğrusal olasılık modelleri (M1, M2, M2k, M3), aracılık ayrıştırması (log-doğrusal ve kategorik gecikme denetimiyle), kanal içi ve birleşik araç değişken tahminleri (tatil yakınlığı, kurum kuyruğu), Oster sınırı (kapalı çözüm, yollar için M1, gecikme için M2 kurgusu, R_max duyarlılığı, doğrusal yaklaşım karşılaştırma için ayrıca yazılır), hücre içi model, şirket-yılları bölmeyen şikâyet ağırlıklı terciller ve taban etkisi sınamaları, ana terimli birini dışarıda bırakma modeli, şirket ve alınma günü düzeyinde iki yönlü kümeleme, sağlamlık R1-R5 ve R9-R12 | `cikti/sonuclar_ara.json` |
| `analiz/06b_ek_saglamlik.py` | R7 lojistik model ortalama marjinal etkileri (%10 rastgele alt örneklem, en büyük 50 şirket, ürün-konu ve yıl kuklaları), R8 alt örneklem kararlılığı, ürün ailesi ayrışması (en az 20.000 şikâyetli aileler), Benjamini-Hochberg düzeltmesi | `cikti/sonuclar.json` |
| `analiz/06c_arac_denge.py` | Araç değişkenin denge ve plasebo sınamaları, tatil aracının kaydırdığı gecikme aralığı, kuyruk aracının kapsam ve tatil denetimi sınamaları | `cikti/sonuclar.json` (ek alanlar) |
| `analiz/06d_ppml.py` | Göreli ölçekte Poisson sözde en çok olabilirlik (PPML) modelleri, ayrışma nedeniyle düşen kayıt sayıları ve PPML örnekleminde yeniden tahmin edilen doğrusal olasılık modelleri | `cikti/sonuclar.json` (ppml alanı) |
| `analiz/07_kredi_raporlama.py` | Sağlamlık R6: kredi sicili ürünleri dahil (15,4 milyon şikâyet) | `cikti/saglamlik_R6.json` |
| `analiz/08_sekiller.py` | Şekil 1 (çizgi türleri göstergeli) ve Şekil 2 (gri tonlu) | `cikti/sekil1_model_tr.png`, `cikti/sekil2_tahmin_tr.png` |
| `analiz/09_guc_simulasyonu.py` | 2 × 2 senaryo deneyi için Monte Carlo güç simülasyonu (varsayımsal oranlar, gözlenmiş veri değildir) | `cikti/guc_simulasyonu.json` |
| `analiz/10_kaynak_dogrulama.py` | Kaynakların Crossref'te yeniden doğrulanması, tam metinden sayfa numaralı alıntılar ve özetle alıntı eşleşmesi | `cikti/kaynak_dogrulama.json`, `cikti/kaynak_dogrulama_raporu.md`, `cikti/kaynak_kanit.csv` |
| `analiz/11_veri_cikarma_formu.py` | Doldurulmuş veri çıkarma formu | `literatur/veri_cikarma_formu.csv` |
| `analiz/ortak.py` | Ortak işlevler (veri okuma, değişken üretimi, model sarmalayıcı). Sabit etkiler ardışık izdüşüm algoritmasıyla (pyfixest MapDemeaner, tolerans 1e-07) arındırılır | |
| `analiz/sentez.py` | Literatür sentezinin verisi: Tablo 1 satırları, dışlanan kaynaklar, özetten ve tam metinden alıntılar | |
| `makale/kaynakca.py` | Crossref kayıtlarından APA 7 künye ve metin içi atıf üretimi. Crossref kaydının eksik bıraktığı alanlar belgelenmiş düzeltme tablolarıyla tamamlanır (örnek: Tushman ve Nadler 1978 için sayfa aralığı 613–624, Semantic Scholar kaydından) | |

Rastgelelik içeren her adımda tohum 20261126 kullanılır.

## Yöntem notları

Makaledeki özet anlatımların ayrıntısı aşağıdadır. Sayılar `cikti/sonuclar.json` dosyasındaki alanlardan okunur (alan adları ters tırnak içinde).

**Sabit etkiler ve eksik değerler.** `ay` takvim yılı ve ayıdır (Nisan 2017-Haziran 2026, 111 dönem), `hgun` haftanın günüdür. `urun_konu`, uyumlulaştırılmış ürün ailesi ile CFPB'nin konu (Issue) alanının birleşimidir. Ürün sınıflamasının 2017 ve 2023 değişiklikleri ürün ailesi eşlemesiyle karşılanır (`analiz/04_veri_hazirla.py`). 2025-2026 alt dönemi tümüyle 2023 değişikliğinden sonradır ve hücre içi karşılaştırma aynı ay içindeki şikâyetleri eşler. Eksik eyalet ve posta kodu `Bilinmiyor`, eksik alt ürün ve alt konu `-` sınıfı olarak kodlanır (`analiz/ortak.py`). Hiçbir kayıt eksik değer nedeniyle tahminden düşmez. M1 ve M2 modellerinde düşen 7.539 kayıt tek gözlemli sabit etki hücreleridir. Etiket sütunundaki boşluk yaşlı tüketici ve asker etiketinin bulunmadığını gösterir (kukla 0).

**H3 örneklemi ve standartlaştırma.** Ana örneklemden H3 örneklemine geçişte düşen 252.928 kaydın 96.429'u 2017'de alınan şikâyetlerdir (önceki yıl ölçüsü tanımsız), 156.499'u önceki yılda 30 şikâyet eşiğinin altında kalan şirket-yıllardır (`h3_orneklem`). 2018 şikâyetlerinin önceki yıl oranı 24 Nisan-31 Aralık 2017 kayıtlarından hesaplanır. Eğilim şikâyet düzeyinde standartlaştırılır (H3 örnekleminde ortalama 0,2040, standart sapma 0,2211). Düşük tercilin ve %5 altının dışarıda bırakıldığı modeller H3 örnekleminin z puanını korur. Birini dışarıda bırakma (LOO) ölçüsü, şirketin önceki yıl şikâyetin kendi ürün ailesi dışında en az 30 şikâyeti varsa tanımlıdır (1.750.235 şikâyet, 493.027 şikâyette tanımsız) ve kendi örnekleminde standartlaştırılır (ortalama 0,2162, standart sapma 0,2090). Bu ölçü şirket-yıl içinde ürün ailesine göre değiştiği için ana terimi şirket-yıl sabitince soğurulmaz ve modele ayrıca girer (`modeller.M3_loo`).

**Kümeleme.** Standart hatalar şirket düzeyinde kümelenir. Şirket ve alınma günü düzeyinde iki yönlü kümeleme `saglamlik.R2b_iki_yonlu_gun` (M1, M2, M2k) ve `modeller.M3b_iki_yonlu_gun` (M3) alanlarındadır. M1, M2 ve M3 modellerinde standart hatalar %1'den az değişir. M2k modelinde bir günlük gecikme kategorisinin standart hatası 0,201'den 0,175 yüzde puana iner, diğer kategorilerde değişim %2'nin altındadır.

**Araç değişkenler.** İki araç ayrı ayrı kullanılır. İlk aşama ve iki aşamalı modeller M2'nin sabit etkilerini ve kontrollerini, birleşik örneklemde ayrıca kurumlar arası yol kuklasını içerir. Tatil yakınlığı, şikâyetin alındığı gün ile izleyen iki gün içinde bir federal tatil bulunmasıdır (pandas `USFederalHolidayCalendar`, 2017-2026). Tatil yakınlığı araç örnekleminde gecikmenin en az 1, 2, 4 ve 8 gün olma olasılığını sırasıyla 2,7, 12,1, 7,7 ve 0,8 yüzde puan kaydırır (`icsellik.arac_aralik`): kaydırılan gecikmeler çoğunlukla 2-7 gün aralığındadır ve iki aşamalı tahmin bu aralığa özgüdür. Kuyruk aracı, alınma günü CFPB'ye bütün ürünlerde (kredi sicili dâhil) gelen ve odak şirkete ait olmayan şikâyet sayısının logaritmasıdır. İlk aşama katsayısı −0,110'dur (F = 39,1, iki yönlü 10,4). Tatil yakınlığı denetlendiğinde −0,088 (F = 26,8, iki yönlü 6,7), kredi sicili dışındaki günlük sayımla −0,043 (F = 8,2, iki yönlü 0,7), ikisi birlikte −0,022 olur (p = 0,121) (`icsellik.kuyruk_kapsam`). Doğrudan yoldaki plasebo sınaması betimsel bir denetimdir: çevrim içi form tatilde de açık olduğu için dışlama varsayımını aracılı ve kurumlar arası yollar için kanıtlamaz.

**Gerçeklik sınamasındaki 32 tatil.** `analiz/02_gerceklik_ic.py`, 2018-2025 yıllarının Yılbaşı, 4 Temmuz, Şükran Günü ve Noel günlerini (8 yıl × 4 gün) aynı ay ve aynı hafta günü ortancasıyla karşılaştırır. Bu sınama araç değişkendeki tatil tanımından bağımsızdır.

**Oster sınırı.** Ana değerler R_max = 1,3 × R² içindir. `icsellik.oster.<değişken>.delta_rmax` alanı R_max = 1,5 × R², 2 × R² ve 1 için aynı kestiriciyi verir (aracılı yol 4,36, 2,18 ve 0,98; kurumlar arası yol −1,05, −0,52 ve −0,24; gecikme 0,61, 0,30 ve 0,14). Gecikmenin kısıtlı modeldeki katsayısı −1,80 yüzde puandır. `icsellik.oster_sabit`, R² artışının %99,997'sinin sabit etkilerden geldiğini gösterir: yalnızca sabit etkilerle R² 0,310989, kontrollerle 0,310997'dir. Sabit etkiler kısıtlı modele de konduğunda R² hareketi sıfıra yakın kaldığı için δ bilgi taşımaz ve bu nedenle ayrıca raporlanmaz.

**Aracılık.** `aracilik.<yol>.pay` log-doğrusal gecikme terimiyle dolaylı payı (%5,4 ve %19,7), `pay_kategorik` gecikme kategorileriyle denetlendiğinde toplam farktaki azalmayı (%4,3 ve %3,9) verir.

**PPML.** Tümü telafisiz sabit etki hücreleri tahminden düşer (`ppml.M2.n_ayrisma` 613.636, `ppml.M3.n_ayrisma` 481.558). `ppml.dom_M2` ve `ppml.dom_M3`, ölçek farkını örneklem farkından ayırmak için doğrusal olasılık modelini PPML'nin tahmin örnekleminde yeniden kurar (M2: aracılı −2,43, kurumlar arası −1,56, gecikme −0,73 yüzde puan; M3 çarpımları −1,43, 0,02 ve −0,51). `ppml.olcek_beklenen`, sabit bir göreli farkın eğilimle ölçeklenmesinden beklenen mutlak çarpım büyüklüğünün yaklaşık değeridir: aracılı yol −2,45, kurumlar arası yol −1,54, gecikme −0,73 yüzde puan (M3'te gözlenen çarpımlar −1,82, −0,39 ve −0,53).

**Alt kanallar ve alt örneklemler.** `saglamlik.R9_alt_kanal`, M2 modelinde aracılı yol kuklasını dört alt kanal kuklasına ayırır (karşılaştırma doğrudan yoldur): telefon −1,47 (SH 0,50, 112.004 şikâyet), posta −3,52 (0,61, 30.341), faks −1,17 (0,90, 6.107), e-posta −5,54 (5,15, 41). `saglamlik.R8_veri_miktari`: her örneklem oranı için 20 rastgele alt örneklem.

**Eşikler.** Gecikme modele 60 günde kırpılarak girer (`analiz/ortak.py`). Gecikmenin en üst %1'i dışarıda bırakıldığında (`saglamlik.R5_gecikme_ust1_haric`, 2.464.549 şikâyet) aracılı yol −1,92, kurumlar arası yol −1,49, gecikme −0,44 yüzde puandır. Önceki yıl 30 şikâyet eşiği 156.499 şikâyeti H3 örnekleminin dışında bırakır (`h3_orneklem.dusen_esik`). Bu eşik için ayrı bir duyarlılık çözümlemesi yapılmamıştır.

**Güç simülasyonu.** `analiz/09_guc_simulasyonu.py` varsayımsal oranlarla çalışır: taban olasılığı 0,30, iki yönlü α = 0,05, 20.000 yineleme. `idari_kalibrasyon` senaryosunda (ana farklar 2 ve 10, çarpım terimi 3,3 yüzde puan) %80 güç için koşul başına 6.750 (toplam 27.000), `temel` senaryoda (çarpım terimi 10 yüzde puan) koşul başına 750 (toplam 3.000) katılımcı gerekir.

## Klasörler

- `cikti/`: analiz sonuçları (JSON), şekiller, kaynak doğrulama çıktıları.
- `literatur/`: sorgu metinleri, ham Crossref kayıtları, aday DOI listesi, kaynak kayıtları, özetler, veri çıkarma formu (33 içerik kaynağı) ve dışlanan kaynakların gerekçeli listesi (`dislanan_kaynaklar.csv`).
- `veri/`: ham ve türetilmiş veri dosyaları (depoda yer almaz).

## Veri ve özetler

CFPB verisi kamu malıdır. Özet metinleri yayıncıların Crossref, OpenAlex ve Semantic Scholar kayıtlarından alınmıştır ve hakları yayıncılara aittir.

Makaledeki 41 DOI'li kaynağın atıfları 28 Aralık 2026 tarihinde kaynakların tam metinleri üzerinden denetlenmiştir. Destekleyen kısa alıntılar sayfa numaralarıyla `cikti/kaynak_kanit.csv` ve `literatur/veri_cikarma_formu.csv` dosyalarındadır. Yayınların PDF'leri telif hakkı nedeniyle depoda yer almaz.
