# -*- coding: utf-8 -*-
"""Literatur sentezinin veri kaynagi: Tablo 1 satirlari (LIT), uygunluk asamasinda dislanan kaynaklar (DISLANAN),
her kaynak icin ozetten birebir alinti (KANIT), veri cikarma formunun ozetten doldurulan alanlari (EL) ve
yontem ile yazilim kaynaklari (YONTEM). Makale tablolari, kaynak dogrulama ve veri cikarma formu bu dosyayi okur."""

LIT = [  # kaynak, tema, desen ve veri, ozetteki ana sonuc, nitelik, modelle baglanti
 ('galbraith', 'D, Y', 'Kavramsal kuram', 'İş belirsizliği ile örgüt biçimi arasındaki bağı bilişsel sınırlarla açıklar', '1', 'Kuram (H1, H3)'),
 ('tushman', 'D, Y', 'Kavramsal kuram', 'Belirsizlik ve bilgi işleme kavramları tasarım literatürünü bütünleştirir', '1', 'Kuram (H1, H3)'),
 ('lebaron', 'D', 'Görüntü ve görüşme verisi, etnometodoloji', 'Devir rutininin sıralı yapısı esnek yürütmeye olanak verir', '1', 'Sınır koşulu (H1)'),
 ('arora', 'D', 'Kavramsal model ve vaka çalışması', 'Devir eğitimi iletişim ve profesyonellik yetkinliklerine dayanmalıdır', '1', 'Öncül (H1)'),
 ('leyer', 'D', '1.010 iş akışı modeli, yöntem sınaması', 'Devir iş bölümüne olanak verir, hataya açık arayüz yaratır', '1', 'Öncül (H1)'),
 ('chacon', 'D, G', 'Dört ön kayıtlı deney', 'Erken ve tüketicinin başlattığı aktarım, gecikmiş aktarıma tercih edilir', '3', 'Öncül (H2), müşteri tarafı'),
 ('zhang', 'D', 'İki senaryo deneyi (N = 800 ve 1.200)', 'Aktarımı başlatan taraf memnuniyet aracılarının payını değiştirir', '3', 'Bağlam (H1)'),
 ('lee', 'Ş', '2 × 2 çevrim içi deney, 480 öğrenci', 'Çevrim içi alıcılar çevrim içi şikâyete yönelir', '3', 'Seçim riski (yöntem)'),
 ('frasquet', 'Ş', 'Anket, gizil sınıf çözümlemesi', 'Şikâyet kanalı kullanımında dört örüntü vardır', '2', 'Seçim riski (yöntem)'),
 ('dobrajska', 'Y', '761 karar görevi, mikro düzey firma verisi ve regresyon', 'Bilgi işleme yoğunluğu yetki devrinin derinliğini biçimlendirir', '2', 'Öncül (H3)'),
 ('hewagama', 'Y, T', 'Görüşme ve ikili anket, yapısal model', 'Telafi yetkisi rütbeye göre kademeli dağıtılır', '2', 'Öncül (H3)'),
 ('boshoff', 'Y, T', 'Ön saf çalışanlarında örgütsel öncül modeli', 'Yetkilendirme ve ödüllendirme telafi başarımıyla pozitif bağlantılıdır', '2', 'Öncül (H3)'),
 ('homburg', 'T, Y', 'Yönetici ve müşteri ikili verisi', 'Kurallara ve iklime dayalı yaklaşımlar birbirini tamamlar', '2', 'Öncül (H3)'),
 ('tax', 'T', 'Şikâyetçi müşteri verisi, adalet kuramı', 'Şikâyet sonuç, yöntem ve kişiler arası muameleyle yargılanır', '2', 'Kuram (adalet)'),
 ('smith', 'T', 'Karma desenli senaryo deneyi', 'Başarısızlığa uygun tür ve miktarda telafi tercih edilir', '3', 'Sınır koşulu (parasal telafi)'),
 ('gelbrich', 'T', 'Meta-analiz', 'Dağıtımsal adalet işleme özgü memnuniyette belirleyicidir', '3', 'Sınır koşulu (parasal telafi)'),
 ('taylor', 'G, T', 'Gecikmiş havayolu yolcularıyla görgül sınama', 'Gecikme hizmet yargısını olumsuz duygular aracılığıyla düşürür', '2', 'Öncül (H2)'),
 ('gimpel', 'K', 'CFPB şikâyetleri, beş yıl, bölge düzeyi', 'Şikâyetler çoğunlukla orta ve üst gelirli ipotekli nüfustan gelir', '2', 'Dış geçerlilik'),
 ('hayes', 'K', 'CFPB şikâyetleri, farkların farkı', 'Şikâyet tehdidi bankaların ücret davranışını değiştirir', '3', 'Rakip sav (H1b, gözetim)'),
 ('dou', 'K, G', 'CFPB açıklaması ve ipotek başvuruları', 'Kamuya açıklama piyasa disiplinini artırır', '3', 'Rakip sav (H1b, gözetim)'),
 ('ayres', 'K, G', '110.000 CFPB şikâyeti, regresyon', 'Yanıt süresi ve itirazlar firmaya, ürüne ve konuya göre değişir', '2', 'Bağlam (H2)'),
 ('begley', 'K', 'Bölge düzeyinde banka sonuçları', 'Kötü hizmet düşük gelirli ve azınlık bölgelerinde daha sıktır', '3', 'Dış geçerlilik'),
 ('estelami', 'K, T', 'CFPB dolandırıcılık şikâyetleri, içerik çözümlemesi', 'CFPB aracılığından sonra da şikâyetçilerin %15’i parasal telafi alır', '2', 'Bağlam (H1)'),
 ('birkenmaier', 'K, D', 'CFPB banka hesabı şikâyetleri, içerik çözümlemesi', 'Eksik ya da yanlış bilgi finansal sıkıntı olasılığını artırır', '2', 'Öncül (H1)'),
 ('haendler', 'K, T', 'CFPB şikâyetleri, posta kodu düzeyi', 'Düşük sosyoekonomik bölgelerde telafi olasılığı %30 düşüktür', '2', 'Dış geçerlilik'),
 ('cui', 'K, T, D', '94.335 CFPB şikâyeti, sabit etkili doğrusal olasılık modeli', 'Anlatı açıklığı ile parasal telafi bağı zengin uzunluk denetiminde kaybolur', '2', 'Sınır koşulu (H1)'),
 ('kutlu', 'K, G', '1.433 çevrim içi şikâyet, tematik çözümleme', 'Gecikmeler ve iletişim eksiklikleri yaygın sorunlardır', '1', 'Türkiye bağlamı'),
 ('kocabas', 'K', '690 çevrim içi şikâyet, içerik çözümlemesi', 'Pazar lideri marka en çok şikâyeti çözüme ulaştırır', '1', 'Türkiye bağlamı'),
 ('akgumus', 'K', 'Banka bildirimleri, makine öğrenmesi', 'İki aşamalı sınıflandırma %70’in üzerinde doğruluk verir', '2', 'Türkiye bağlamı'),
]

DISLANAN = [
 ('10.1007/s12525-020-00414-7', 'Sohbet robotunun sosyal ipuçları bağımsız değişkendir (ölçüt 7)'),
 ('10.1016/j.ijinfomgt.2023.102679', 'Sohbet robotunun özellikleri bağımsız değişkendir (ölçüt 7)'),
 ('10.1108/josm-06-2019-0203', 'Konuşma betiği bağımsız değişkendir (ölçüt 7)'),
 ('10.3390/jtaer21010035', 'Telafi aracısının türü bağımsız değişkendir (ölçüt 7)'),
 ('10.1002/mar.22051', 'Sohbet robotunun insansılığı odak değişkendir (ölçüt 7)'),
 ('10.1108/msq-03-2013-0033', 'Yetki müşteriye verilmektedir, çalışan veya firma yetkisi değişken olarak yer almaz (ölçüt 6)'),
 ('10.29029/busbed.1583605', 'Telafi sonucu ölçülmemekte, hizmet kalitesi ve memnuniyet ölçülmektedir (ölçüt 6)'),
]

# Her kaynak icin ozetten birebir alinti: atif cumlesinin dayandigi ifade. Betik alintinin ozette gectigini dogrular.
# Bir kaynak birden cok cumlede farkli bir ifadeye dayaniyorsa deger sozluktur: anahtar cumlede gecen Turkce ifade, '*' varsayilan alinti.
KANIT = {
 'galbraith': 'explain why task uncertainty is related to organizational form',
 'tushman': 'Concepts of uncertainty and information processing are used to integrate the diverse organization design/structure literatures',
 'lebaron': 'physicians use the sequential features of the handoff routine',
 'arora': 'recommendations are made for formal education based on the core competencies of communication and professionalism',
 'leyer': 'handovers have advantages allowing for specialisation in processes as well as disadvantages by creating erroneous interfaces',
 'chacon': {'*': 'early, user‐initiated transfers are preferred over delayed or those triggered by frustration', 'ön kayıtlı': 'Across four pre‐registered studies'},
 'zhang': 'Transfer initiation further shaped the relative importance of each mediator for satisfaction',
 'lee': 'Consumers who purchased online were more likely to complain online than those who made their purchase offline',
 'frasquet': 'The analysis identifies four customer segments that use complaint channels differently',
 'dobrajska': 'information processing intensity affect (a) the occurrence of delegation',
 'hewagama': 'empowerment strongly related to hierarchical level',
 'boshoff': 'as does empowerment and rewarding them for service excellence',
 'homburg': 'the study provides evidence of a primarily complementary relationship between the two approaches',
 'tax': 'customers evaluate complaint incidents in terms of the outcomes they receive, the procedures used to arrive at the outcomes, and the nature of the interpersonal treatment',
 'smith': 'customers prefer to receive recovery resources that “match” the type of failure they experience',
 'gelbrich': 'distributive justice as the salient driver of service recovery is only true for transaction-specific satisfaction',
 'taylor': 'this impact is mediated by negative affective reactions to the delay',
 'gimpel': 'The filing of complaints is mostly responsive to the presence of middle and upper income populations with mortgages',
 'hayes': 'the threat of consumer complaints to a government agency affects how banks treat their customers',
 'dou': {'*': 'We find a greater reduction in mortgage applications to banks that receive more mortgage complaints', 'ortalamaya': 'exhibits faster mean reversion after the publication of the database',
         'piyasa disiplin': 'the public disclosure of mortgage complaints enhances product market discipline', 'banka davranışını': 'the public disclosure of mortgage complaints enhances product market discipline'},
 'ayres': {'*': 'respond differently to complaints about different products and based on different issues, generating significant differences in timeliness of response', 'daha geç yanıt': 'were significantly less timely in responding to consumer complaints than the average financial institution'},
 'begley': 'poor customer service by retail banks is significantly higher in areas with higher proportions of poor and minority borrowers',
 'estelami': 'Even after CFPB intermediation, only 15% of complainants receive some form of financial relief',
 'birkenmaier': "staff’s inability to solve their customer issues, weak engagement with their customers, and lack of or wrong information provided",
 'haendler': '30% less likely to be resolved with the consumer receiving financial restitution',
 'cui': {'*': 'Thus the primary positive associations are sensitive to richer length adjustment', 'açıklığını ölçmüş': 'whether predicted clarity and coherence are associated with company-reported monetary relief'},
 'kutlu': 'iş süreçlerindeki gecikmeler, müşteri hizmetleri ile iletişim eksiklikleri',
 'kocabas': 'en çok şikâyeti çözüme ulaştıran',
 'akgumus': 'iki aşamalı yaklaşımla sınırlı sayıda veri setiyle çalışılarak doğruluk değerlerini yüzde yetmişin üzerine',
 'tuncez': 'internet bankacılığının hizmet kalitesinin müşteri memnuniyeti üzerine etkisini belirlemek',
 'greene': 'the incidental parameters problem that raises questions about the statistical properties of the ML estimator',
 'horrace': 'provides sufficient conditions for unbiasedness and consistency to hold',
 'abadie': 'clustered standard errors adjust for the correlations induced by sampling the outcome variable from a data-generating process with unobserved cluster-level components',
 'cameron': 'enables cluster-robust inference when there is two-way or multiway clustering that is nonnested',
 'staiger': 'whereas TSLS estimates with many instruments approach the OLS estimate',
 'oster': 'it is necessary to take into account coefficient and R-squared movements',
 'bh': 'controlling the expected proportion of falsely rejected hypotheses',
 'correia': 'modified version of the iteratively reweighted least-squares algorithm that allows for fast estimation in the presence of HDFE',
 'gaure': 'we show how to sweep out multiple fixed effects from the normal equations',
 'imai': 'offers the definition, identification, estimation, and sensitivity analysis of causal mediation effects without reference to any specific statistical model',
 'olea': 'We develop a test for weak instruments in linear instrumental variables regression that is robust to heteroscedasticity, autocorrelation, and clustering',
}
YAZILIM = {'duckdb', 'pandas', 'statsmodels', 'numpy', 'scipy', 'mpl'}
YONTEM = ['greene', 'horrace', 'abadie', 'cameron', 'staiger', 'oster', 'bh', 'correia', 'gaure', 'imai', 'olea', 'duckdb', 'pandas', 'statsmodels', 'numpy', 'scipy', 'mpl']

# anahtar: (orneklem, bagimsiz degiskenler, bagimli degiskenler, tema atama gerekcesi)
EL = {
 'galbraith': ('Uygulanmaz (kavramsal)', 'İş belirsizliği', 'Örgüt biçimi, tasarım stratejileri', 'Bilgi işleme kapasitesi devir (D) ve yetki (Y) tasarımının kuramsal temeli'),
 'tushman': ('Uygulanmaz (kavramsal)', 'Belirsizlik, bilgi işleme', 'Örgüt tasarımı seçenekleri', 'Örtüşme kavramı D ve Y temalarını bağlar'),
 'lebaron': ('Yoğun bakım hekimleri, görüşme ve video kaydı', 'Devir rutininin sıralı yapısı', 'Esnek ve anlaşılır devir yürütümü', 'Devir yapısını doğrudan çözümler (D)'),
 'arora': ('Tek kurum vaka çalışması', 'Bakım devirleri', 'Hasta ve hekim sonuçları', 'Devrin sonuç üzerindeki işleyişini kavramsallaştırır (D)'),
 'leyer': ('1.010 iş akışı modeli', 'Rol ve birim yapısı', 'Devir yoğunluğu', 'Devri kurumsal kayıtlardan ölçer (D), betimsel yöntem çalışması'),
 'chacon': ('Dört deney: N = 200, 75, 300, 160', 'Yanıt hızı, özerklik, aktarım zamanı ve başlatanı', 'Sohbet robotu kabulü, aktarım tercihi', 'Aktarım (D) ve gecikmeyi (G) bağımsız değişken yapar'),
 'zhang': ('İki deney: N = 800 ve 1.200', 'İletişim tarzı, sıra, aktarımı başlatan', 'Müşteri memnuniyeti, aracı değişkenler', 'Aktarımı başlatan tarafı değişken yapar (D)'),
 'lee': ('480 lisans öğrencisi', 'Satın alma ortamı, memnuniyetsizlik düzeyi', 'Şikâyet kanalı seçimi', 'Kanal seçimini bağımlı değişken yapar (C)'),
 'frasquet': ('İspanya, çok kanallı giyim alıcıları, çevrim içi anket', 'Kanal kullanım örüntüleri', 'Şikâyet kanalı kullanımı, ilişki kalitesi', 'Şikâyet kanalını değişken yapar (C)'),
 'dobrajska': ('761 karar görevi, Fortune 50 firması', 'Bilginin uzmanlaşması, uzmanlık eşleşmesi, bilgi işleme yoğunluğu', 'Yetki devri ve devrin derinliği', 'Yetki devrini bağımlı değişken yapar (Y)'),
 'hewagama': ('Sri Lanka, 30 otel, ikili anket', 'İK uygulamaları, yetkilendirme', 'Telafi başarımı, iş doyumu', 'Telafi yetkisini (Y) ve telafi başarımını (T) ölçer'),
 'boshoff': ('Ön saf hizmet çalışanları', 'Örgütsel bağlılık, yetkilendirme, ödüllendirme', 'Telafi başarımı, ayrılma niyeti, iş doyumu', 'Yetkilendirme (Y) ve telafi başarımı (T)'),
 'homburg': ('Yönetici ve şikâyetçi müşteri ikili verisi', 'Kurallara dayalı ve iklime dayalı yaklaşım', 'Adalet algısı, memnuniyet, sadakat', 'Şikâyet yönetimi tasarımı (T) ve tamamlayıcılık (Y)'),
 'tax': ('Şikâyetçi müşteriler', 'Dağıtımsal, işleyişsel, etkileşimsel adalet', 'Memnuniyet, güven, bağlılık', 'Adalet boyutlarını ve sonucu ölçer (T)'),
 'smith': ('Restoran ve otel müşterileri, karma desen', 'Başarısızlık türü ve büyüklüğü, telafi türü', 'Memnuniyet', 'Telafi türünü değişken yapar (T)'),
 'gelbrich': ('Meta-analiz', 'Tazminat, çalışan davranışı, örgütsel işleyiş', 'Adalet algısı, memnuniyet, sadakat', 'Telafi sonucu ve adalet (T)'),
 'taylor': ('Gecikmiş havayolu yolcuları', 'Gecikme süresi, atıf, zamanın doluluğu', 'Duygusal tepki, hizmet yargısı', 'Gecikmeyi bağımsız değişken yapar (G), sonuç yargısı (T)'),
 'gimpel': ('CFPB şikâyetleri, beş yıl, bölge düzeyi', 'Gelir, ipotek, danışmanlık hizmetleri', 'Şikâyet sıklığı', 'Kurumsal şikâyet kaydını bağımlı değişken yapar (K)'),
 'hayes': ('CFPB şikâyetleri ve banka ücretleri', 'Yerel güven düzeyi, CFPB kuruluşu', 'Şikâyet sayısı, ücretler', 'Kurumsal şikâyet kaydını kullanır (K)'),
 'dou': ('CFPB ipotek şikâyetleri ve ipotek başvuruları', 'Şikâyetlerin kamuya açıklanması', 'İpotek başvuruları, aylık şikâyet sayısı', 'Kurumsal şikâyet kaydını (K) ve açıklama sonrası zaman örüntüsünü (G) kullanır'),
 'begley': ('ABD banka hizmetleri, bölge düzeyi', 'Bölgenin gelir ve azınlık bileşimi, düzenleme', 'Yanlış satış, dolandırıcılık, hizmet kalitesi', 'Kurumsal şikâyet kaydına dayalı hizmet kalitesi (K)'),
 'estelami': ('CFPB kredi kartı dolandırıcılığı şikâyetlerinden rastgele örneklem', 'İçerik çözümlemesi kategorileri', 'Finansal sıkıntı, parasal telafi', 'Kurumsal kayıt (K) ve telafi sonucu (T)'),
 'birkenmaier': ('CFPB banka hesabı şikâyetleri, 2022-2023, sistematik örneklem', 'Sorun türleri, personel ve bilgi sorunları', 'Finansal sıkıntı olasılığı', 'Kurumsal kayıt (K) ve bilgi aktarımı (D)'),
 'haendler': ('CFPB şikâyetleri, posta kodu düzeyi', 'Sosyoekonomik düzey, yönetim dönemi', 'Parasal telafi', 'Kurumsal kayıt (K) ve telafi sonucu (T)'),
 'cui': ('94.335 CFPB şikâyeti, 2023-2024', 'Anlatı açıklığı ve tutarlılığı', 'Parasal telafi', 'Kurumsal kayıt (K), telafi sonucu (T) ve bilgi aktarımının ölçüsü olarak anlatı açıklığı (D), sınır koşulu'),
 'ayres': ('110.000 CFPB şikâyeti', 'Firma, ürün, konu, posta kodu bileşimi', 'Yanıt süresi, tüketici itirazı, şikâyet sıklığı', 'Kurumsal kayıt (K) ve firma yanıt süresi (G)'),
 'kutlu': ('1.433 çevrim içi sigorta şikâyeti', 'Ürün grubu, şikâyet konusu', 'Şikâyet konuları, yanıt durumu', 'Çevrim içi şikâyet kaydı (K) ve gecikme (G)'),
 'kocabas': ('690 çevrim içi giyim şikâyeti', 'Marka', 'Çözüme ulaşma, teşekkür, memnuniyet', 'Çevrim içi şikâyet kaydı (K)'),
 'akgumus': ('Banka müşteri bildirimleri veri seti', 'Metin özellikleri, algoritma', 'Sınıflandırma doğruluğu', 'Kurumsal bildirim kaydı (K)'),
}

def alinti(k, cumle=''):
    """Atif cumlesine karsilik gelen ozet alintisi."""
    v = KANIT.get(k, '')
    if isinstance(v, dict):
        return next((q for a, q in v.items() if a != '*' and a in cumle), v['*'])
    return v
