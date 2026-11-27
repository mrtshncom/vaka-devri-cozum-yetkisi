# -*- coding: utf-8 -*-
"""Analiz orneklemini kurar. Ham dosya degistirilmez, turetilmis dosya veri/analiz.parquet olarak yazilir. Orneklem akisi cikti/orneklem_akisi.json dosyasina yazilir."""
import duckdb, pathlib, json
KOK = pathlib.Path(__file__).resolve().parent.parent
PQ = KOK/'veri'/'complaints.parquet'; OUT = KOK/'veri'/'analiz.parquet'
BAS, SON = '2017-04-24', '2026-06-30'
con = duckdb.connect()
con.execute(f"""
create table h as select *, cast("Date received" as date) dr, cast("Date sent to company" as date) ds from '{PQ}';
create table g as select dr, count(*) n_gun from h group by 1;
create table fg as select dr, Company, count(*) n_fg from h group by 1,2;
""")
aile = """case
 when Product like 'Credit reporting%' then 'Kredi raporlama'
 when Product in ('Checking or savings account','Bank account or service') then 'Mevduat hesabı'
 when Product in ('Credit card','Credit card or prepaid card','Prepaid card') then 'Kredi ve ön ödemeli kart'
 when Product in ('Money transfer, virtual currency, or money service','Money transfers','Virtual currency') then 'Para transferi'
 when Product = 'Mortgage' then 'Konut kredisi'
 when Product = 'Debt collection' then 'Borç tahsilatı'
 when Product = 'Student loan' then 'Öğrenim kredisi'
 when Product in ('Vehicle loan or lease','Consumer Loan') then 'Taşıt kredisi'
 when Product like 'Payday loan%' then 'Kısa vadeli ve bireysel kredi'
 else 'Diğer' end"""
con.execute(f"""
create table a as
select h."Complaint ID" id, h.dr, h.ds, date_diff('day', h.dr, h.ds) gecikme,
 {aile} urun_ailesi, h.Product urun, h."Sub-product" alt_urun, h.Issue konu, h.Company sirket, h.State eyalet,
 h."Submitted via" kanal, h."Sub-issue" alt_konu, h."ZIP code" zip, left(h."ZIP code", 3) zip3,
 case when h."Submitted via"='Web' then 'Doğrudan' when h."Submitted via"='Referral' then 'Kurumlar arası' else 'Aracılı' end yol,
 h."Company response to consumer" yanit, h."Timely response?" zamaninda_ham, h.Tags etiket,
 case when h."Company response to consumer" in ('Closed with monetary relief','Closed with non-monetary relief','Closed with relief') then 1 else 0 end telafi,
 case when h."Company response to consumer"='Closed with monetary relief' then 1 else 0 end parasal,
 case when h."Timely response?"='Yes' then 1 else 0 end zamaninda,
 case when h.Tags like '%Older American%' then 1 else 0 end yasli, case when h.Tags like '%Servicemember%' then 1 else 0 end asker,
 year(h.dr) yil, strftime(h.dr,'%Y-%m') ay, dayofweek(h.dr) hgun,
 g.n_gun, fg.n_fg
from h join g using(dr) join fg on fg.dr=h.dr and fg.Company=h.Company
where h.dr between '{BAS}' and '{SON}';
""")
# sirketin onceki yil telafi egilimi (kredi raporlama disi, en az 30 kapanmis sikayet)
con.execute("""
create table fy as select sirket, yil, count(*) n_fy, avg(telafi) tel_fy from a
 where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') group by 1,2;
create table fyk as select sirket, yil, urun_ailesi, count(*) n_fyk, sum(telafi) s_fyk from a
 where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') group by 1,2,3;
create table b0 as select a.*, fy.tel_fy onceki_telafi, fy.n_fy onceki_n,
 case when fy.n_fy - coalesce(fyk.n_fyk,0) >= 30 then (fy.tel_fy*fy.n_fy - coalesce(fyk.s_fyk,0))/(fy.n_fy - coalesce(fyk.n_fyk,0)) end onceki_telafi_loo
 from a left join fy on fy.sirket=a.sirket and fy.yil=a.yil-1 and fy.n_fy>=30
 left join fyk on fyk.sirket=a.sirket and fyk.yil=a.yil-1 and fyk.urun_ailesi=a.urun_ailesi;
""")
con.execute("create table b as select * from b0")
# orneklem akisi (ham veriden ana orneklege)
AK = {}
AK['sutunlar'] = [r[0] for r in con.execute(f"describe select * from '{PQ}'").fetchall()]   # dosyada anlati ve onay sutunu yer almaz
AK['ham'] = con.execute("select count(*) from h").fetchone()[0]
AK['once_2017'] = con.execute(f"select count(*) from h where dr < '{BAS}'").fetchone()[0]
AK['sonra_2026'] = con.execute(f"select count(*) from h where dr > '{SON}'").fetchone()[0]
AK['donem'] = con.execute("select count(*) from b").fetchone()[0]
AK['kredi_raporlama'] = con.execute("select count(*) from b where urun_ailesi='Kredi raporlama'").fetchone()[0]
for ad, y in [('suren', 'In progress'), ('suresinde_yanitsiz', 'Untimely response'), ('yanit_bos', '')]:
    AK[ad] = con.execute(f"select count(*) from b where urun_ailesi<>'Kredi raporlama' and yanit='{y}'").fetchone()[0]
AK['ana'] = con.execute("select count(*) from b where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','')").fetchone()[0]
AK['eyalet_bos_ana'] = con.execute("select count(*) from b where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') and coalesce(eyalet,'')=''").fetchone()[0]
AK['zip_bos_ana'] = con.execute("select count(*) from b where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') and coalesce(zip,'')=''").fetchone()[0]
AK['alt_konu_bos_ana'] = con.execute("select count(*) from b where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') and coalesce(alt_konu,'')=''").fetchone()[0]
AK['alt_urun_bos_ana'] = con.execute("select count(*) from b where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') and coalesce(alt_urun,'')=''").fetchone()[0]
AK['etiket_bos_ana'] = con.execute("select count(*) from b where urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') and coalesce(etiket,'')=''").fetchone()[0]
AK['haziran_2026_suren_pay'] = con.execute("select avg((yanit='In progress')::int) from b where dr between '2026-06-01' and '2026-06-30'").fetchone()[0]
json.dump(AK, open(KOK/'cikti'/'orneklem_akisi.json', 'w'), indent=1, default=float); print(AK)
con.execute(f"copy b to '{OUT}' (format parquet, compression zstd)")
R = dict(zip(['toplam','kredi_rap_disi','kapanmis_kr_disi','negatif_gecikme'], con.execute("""select count(*), sum(case when urun_ailesi<>'Kredi raporlama' then 1 else 0 end),
 sum(case when urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','') then 1 else 0 end), sum(case when gecikme<0 then 1 else 0 end) from b""").fetchone()))
print(R); print(con.execute("select urun_ailesi, count(*), avg(telafi), avg(parasal), avg(zamaninda) from b group by 1 order by 2 desc").df())
print(con.execute("select yol, count(*), avg(telafi), avg(gecikme), avg(zamaninda) from b where urun_ailesi<>'Kredi raporlama' group by 1").df())
