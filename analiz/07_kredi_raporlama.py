# -*- coding: utf-8 -*-
"""Saglamlik R6: kredi raporlama urunleri dahil tum kapanmis sikayetler, ana kurgunun sabitleri (sirket x yil).
Bellek icin sabit etki degiskenleri kucuk esleme tablolariyla tamsayi kodlanir, DuckDB bellegi sinirlanir ve model veriyi
kopyalamadan ve saklamadan tahmin edilir. Satir sirasi sikayet numarasina gore sabittir."""
import duckdb, pyfixest as pf, numpy as np, json, pathlib, warnings
warnings.filterwarnings('ignore')
KOK = pathlib.Path(__file__).resolve().parent.parent
con = duckdb.connect(config={'memory_limit': '3GB', 'temp_directory': str(KOK/'veri'/'gecici')})
con.execute(f"create view v as select * replace (coalesce(eyalet,'') as eyalet) from '{KOK/'veri'/'analiz.parquet'}' where yanit not in ('In progress','Untimely response','')")
for ad, s in [('sy', 'sirket, yil'), ('si', 'sirket'), ('uk', 'urun_ailesi, konu'), ('ey', 'eyalet'), ('am', 'ay')]:   # benzersiz degerlere sirali tamsayi kod
    con.execute(f"create table {ad} as select *, row_number() over (order by {s})::int {ad}_kod from (select distinct {s} from v)")
df = con.execute("""select telafi::tinyint telafi, yasli::tinyint yasli, asker::tinyint asker,
 (yol='Aracılı')::tinyint aracili, (yol='Kurumlar arası')::tinyint kurumlar, ln(1+least(gecikme,60))::float gec_log,
 sy_kod sirket_yil, si_kod sirket, uk_kod urun_konu, ey_kod::smallint eyalet, am_kod::smallint ay, hgun::tinyint hgun,
 (urun_ailesi='Kredi raporlama')::tinyint kr
 from v join sy using (sirket, yil) join si using (sirket) join uk using (urun_ailesi, konu) join ey using (eyalet) join am using (ay)
 order by cast(id as bigint)""").df()
con.close()
n_ham, kr_pay, telafi_ort = int(len(df)), float(df.kr.mean()), float(df.telafi.mean())
m = pf.feols('telafi ~ aracili + kurumlar + gec_log + yasli + asker | sirket_yil + urun_konu + eyalet + ay + hgun', data=df, vcov={'CRV1':'sirket'},
             demeaner=pf.MapDemeaner(fixef_tol=1e-07), copy_data=False, store_data=False, lean=True)
t = m.tidy()
out = {'n': int(m._N), 'n_ham': n_ham, 'kr_pay_ham': kr_pay, 'kr_pay': kr_pay, 'telafi_ort': telafi_ort,
       'katsayi': {v: {'b': float(t.loc[v,'Estimate']), 'se': float(t.loc[v,'Std. Error']), 'p': float(t.loc[v,'Pr(>|t|)']), 'ci':[float(t.loc[v,'2.5%']), float(t.loc[v,'97.5%'])]} for v in ['aracili','kurumlar','gec_log']}}
json.dump(out, open(KOK/'cikti'/'saglamlik_R6.json','w'), indent=1); print(out)
