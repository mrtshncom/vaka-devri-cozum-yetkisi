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
| `analiz/06_analiz.py` | Betimsel tablolar, şirket × yıl sabitli doğrusal olasılık modelleri (M1, M2, M2k, M3), aracılık ayrıştırması, kanal içi ve birleşik araç değişken tahminleri (tatil yakınlığı, kurum kuyruğu), Oster sınırı (kapalı çözüm, yollar için M1, gecikme için M2 kurgusu, doğrusal yaklaşım karşılaştırma için ayrıca yazılır), hücre içi model, şirket-yılları bölmeyen şikâyet ağırlıklı terciller ve taban etkisi sınamaları, sağlamlık R1-R5 ve R9-R12 | `cikti/sonuclar_ara.json` |
| `analiz/06b_ek_saglamlik.py` | R7 lojistik model ortalama marjinal etkileri (%10 rastgele alt örneklem, en büyük 50 şirket, ürün-konu ve yıl kuklaları), R8 alt örneklem kararlılığı, ürün ailesi ayrışması (en az 20.000 şikâyetli aileler), Benjamini-Hochberg düzeltmesi | `cikti/sonuclar.json` |
| `analiz/06c_arac_denge.py` | Araç değişkenin denge ve plasebo sınamaları | `cikti/sonuclar.json` (ek alanlar) |
| `analiz/06d_ppml.py` | Göreli ölçekte Poisson sözde en çok olabilirlik (PPML) modelleri | `cikti/sonuclar.json` (ppml alanı) |
| `analiz/07_kredi_raporlama.py` | Sağlamlık R6: kredi sicili ürünleri dahil (15,4 milyon şikâyet) | `cikti/saglamlik_R6.json` |
| `analiz/08_sekiller.py` | Şekil 1 ve Şekil 2 (gri tonlu) | `cikti/sekil1_model_tr.png`, `cikti/sekil2_tahmin_tr.png` |
| `analiz/09_guc_simulasyonu.py` | 2 × 2 senaryo deneyi için Monte Carlo güç simülasyonu (varsayımsal oranlar, gözlenmiş veri değildir) | `cikti/guc_simulasyonu.json` |
| `analiz/10_kaynak_dogrulama.py` | Kaynakların Crossref'te yeniden doğrulanması ve özetle alıntı eşleşmesi | `cikti/kaynak_dogrulama.json`, `cikti/kaynak_dogrulama_raporu.md`, `cikti/kaynak_kanit.csv` |
| `analiz/11_veri_cikarma_formu.py` | Doldurulmuş veri çıkarma formu | `literatur/veri_cikarma_formu.csv` |
| `analiz/ortak.py` | Ortak işlevler (veri okuma, değişken üretimi, model sarmalayıcı). Sabit etkiler ardışık izdüşüm algoritmasıyla (pyfixest MapDemeaner, tolerans 1e-07) arındırılır | |
| `analiz/sentez.py` | Literatür sentezinin verisi: Tablo 1 satırları, dışlanan kaynaklar, özetten alıntılar | |
| `makale/kaynakca.py` | Crossref kayıtlarından APA 7 künye ve metin içi atıf üretimi | |

Rastgelelik içeren her adımda tohum 20261126 kullanılır.

## Klasörler

- `cikti/`: analiz sonuçları (JSON), şekiller, kaynak doğrulama çıktıları.
- `literatur/`: sorgu metinleri, ham Crossref kayıtları, aday DOI listesi, kaynak kayıtları, özetler, veri çıkarma formu (33 içerik kaynağı) ve dışlanan kaynakların gerekçeli listesi (`dislanan_kaynaklar.csv`).
- `veri/`: ham ve türetilmiş veri dosyaları (depoda yer almaz).

## Veri ve özetler

CFPB verisi kamu malıdır. Özet metinleri yayıncıların Crossref, OpenAlex ve Semantic Scholar kayıtlarından alınmıştır ve hakları yayıncılara aittir.
