# -*- coding: utf-8 -*-
"""Veri setinin ic tutarlilik ve dogal sureç izleri testleri (sentetik veri sinamasi)."""
import duckdb, json, pathlib, numpy as np
from scipy import stats
KOK = pathlib.Path(__file__).resolve().parent.parent
PQ = KOK/'veri'/'complaints.parquet'; OUT = KOK/'cikti'
con = duckdb.connect(); con.execute(f"""create view c as select *, cast("Date received" as date) dr, cast("Date sent to company" as date) ds,
 try_cast("Complaint ID" as bigint) cid from '{PQ}'""")
q = lambda s: con.execute(s).fetchall()
R = {}
R['satir'] = q("select count(*) from c")[0][0]
R['tekrar_id'] = R['satir'] - q("select count(distinct cid) from c")[0][0]
R['tam_tekrar_satir'] = R['satir'] - q("select count(*) from (select distinct * exclude (cid) from c)")[0][0] if False else None
# 1. ID - tarih tekdüzeligi (aylik medyan ID artiyor mu)
m = q("select date_trunc('month', dr) ay, median(cid) from c group by 1 order by 1")
med = [x[1] for x in m]; R['ay_sayisi'] = len(med)
R['aylik_medyan_id_spearman'] = stats.spearmanr(range(len(med)), med).statistic
R['aylik_medyan_id_azalan_ay'] = int(sum(1 for a,b in zip(med, med[1:]) if b < a))
# 2. Tarih mantigi
R['gonderim_once_alinma'] = q("select count(*) from c where ds < dr")[0][0]
R['gonderim_tarihi_bos'] = q("select count(*) from c where ds is null")[0][0]
# 3. Untimely - timely tutarliligi
R['untimely_yanit_timely_yes'] = q("""select count(*) from c where "Company response to consumer"='Untimely response' and "Timely response?"='Yes'""")[0][0]
R['untimely_yanit_toplam'] = q("""select count(*) from c where "Company response to consumer"='Untimely response'""")[0][0]
# 4. Hiyerarsi: her alt urun tek urune mi bagli
R['alt_urun_birden_fazla_urun'] = q("""select count(*) from (select "Sub-product" from c where "Sub-product"<>'' group by 1 having count(distinct Product)>1)""")[0][0]
R['alt_urun_sayisi'] = q("""select count(distinct "Sub-product") from c where "Sub-product"<>''""")[0][0]
R['urun_konu_cifti'] = q("select count(*) from (select distinct Product, Issue from c)")[0][0]
R['urun_x_konu_olasi'] = q("select count(distinct Product)*count(distinct Issue) from c")[0][0]
# 5. Haftanin gunu ve tatil izleri (2018-2025, Web)
dow = q("""select dayofweek(dr) g, count(*) from c where "Submitted via"='Web' and dr between '2018-01-01' and '2025-12-31' group by 1 order by 1""")
R['web_gun_dagilimi'] = {int(g): n for g, n in dow}
gun = q("""select dr, count(*) n from c where dr between '2018-01-01' and '2025-12-31' group by 1""")
import pandas as pd
g = pd.DataFrame(gun, columns=['d','n']); g['d']=pd.to_datetime(g['d']); g=g.set_index('d').asfreq('D', fill_value=0)
g['dow']=g.index.dayofweek; g['ref']=g.groupby([g.index.year, g.index.month, 'dow'])['n'].transform('median')
tatil = []
for y in range(2018, 2026):
    for d in [pd.Timestamp(y,12,25), pd.Timestamp(y,1,1), pd.Timestamp(y,7,4)]:
        if d in g.index: tatil.append(g.loc[d,'n']/g.loc[d,'ref'])
    nov = pd.date_range(f'{y}-11-01', f'{y}-11-30'); th = [d for d in nov if d.dayofweek==3][3]; tatil.append(g.loc[th,'n']/g.loc[th,'ref'])
R['tatil_gunu_oran_medyan'] = float(np.median(tatil)); R['tatil_gunu_sayisi'] = len(tatil)
R['tatil_gunu_oran_birden_kucuk'] = int(sum(1 for t in tatil if t < 1))
# 6. ZIP - eyalet bolge tutarliligi (USPS ilk hane bolgeleri)
bolge = {'0':'CT MA ME NH NJ PR RI VT VI AE','1':'DE NY PA','2':'DC MD NC SC VA WV','3':'AL FL GA MS TN AA','4':'IN KY MI OH','5':'IA MN MT ND SD WI','6':'IL KS MO NE','7':'AR LA OK TX','8':'AZ CO ID NM NV UT WY','9':'AK CA HI OR WA GU AS MP FM MH PW AP'}
z = q("""select substr("ZIP code",1,1) h, State, count(*) from c where regexp_matches("ZIP code",'^[0-9]') and State<>'' group by 1,2""")
uy = sum(n for h,s,n in z if s in bolge.get(h,'').split()); top = sum(n for h,s,n in z)
R['zip_eyalet_uyum_orani'] = uy/top; R['zip_eyalet_n'] = top
R['zip_maskeli'] = q("""select count(*) from c where "ZIP code" like '%XX%'""")[0][0]
R['zip_bos'] = q("""select count(*) from c where "ZIP code"=''""")[0][0]
# 7. Benford: sirket basina sikayet sayilarinin ilk hanesi
cnt = [r[0] for r in q("select count(*) from c group by Company")]
fd = np.array([int(str(x)[0]) for x in cnt]); obs = np.array([(fd==d).sum() for d in range(1,10)])
exp = np.log10(1+1/np.arange(1,10))*len(fd)
R['benford_sirket_sayisi'] = len(cnt); R['benford_gozlenen'] = obs.tolist(); R['benford_beklenen'] = exp.round(1).tolist()
R['benford_mad'] = float(np.mean(np.abs(obs/len(fd) - exp/len(fd))))
R['benford_ki2'] = float(stats.chisquare(obs, exp).statistic); R['benford_p'] = float(stats.chisquare(obs, exp).pvalue)
# 8. Sirket yogunlasmasi (Zipf/kuyruk) ve eksiklik
R['sirket_sayisi'] = len(cnt)
s = np.sort(np.array(cnt))[::-1]; R['ilk3_pay'] = float(s[:3].sum()/s.sum())
eks = {}
for col in ['Sub-product','Sub-issue','Company public response','State','ZIP code','Tags','Company response to consumer']:
    eks[col] = q(f"""select avg(case when "{col}"='' or "{col}" is null then 1.0 else 0 end) from c""")[0][0]
R['eksik_oran'] = eks
# 9. Sinifiandirma degisimi izi: 2017-04-24 oncesi/sonrasi urun adlari
R['eski_urun_son_tarih'] = str(q("""select max(dr) from c where Product in ('Credit reporting','Bank account or service','Consumer Loan','Payday loan','Prepaid card','Money transfers')""")[0][0])
R['yeni_urun_ilk_tarih'] = str(q("""select min(dr) from c where Product in ('Checking or savings account','Credit card or prepaid card','Vehicle loan or lease')""")[0][0])
json.dump(R, open(OUT/'gerceklik_ic.json','w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
