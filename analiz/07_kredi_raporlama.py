# -*- coding: utf-8 -*-
"""Saglamlik R6: kredi raporlama urunleri dahil tum kapanmis sikayetler, ana kurgunun sabitleri (sirket x yil). Bellek icin sabit etki degiskenleri tamsayi kodlanir."""
import duckdb, pyfixest as pf, numpy as np, json, pathlib, warnings
warnings.filterwarnings('ignore')
KOK = pathlib.Path(__file__).resolve().parent.parent
df = duckdb.sql(f"""select telafi::tinyint telafi, yasli::tinyint yasli, asker::tinyint asker,
 (yol='Aracılı')::tinyint aracili, (yol='Kurumlar arası')::tinyint kurumlar, ln(1+least(gecikme,60))::float gec_log,
 dense_rank() over (order by sirket||'|'||yil)::int sirket_yil, dense_rank() over (order by sirket)::int sirket, dense_rank() over (order by urun_ailesi||'|'||konu)::int urun_konu,
 dense_rank() over (order by coalesce(eyalet,''))::smallint eyalet, dense_rank() over (order by ay)::smallint ay, hgun::tinyint hgun,
 (urun_ailesi='Kredi raporlama')::tinyint kr
 from '{KOK/'veri'/'analiz.parquet'}' where yanit not in ('In progress','Untimely response','')""").df()
m = pf.feols('telafi ~ aracili + kurumlar + gec_log + yasli + asker | sirket_yil + urun_konu + eyalet + ay + hgun', data=df, vcov={'CRV1':'sirket'}, demeaner=pf.MapDemeaner(fixef_tol=1e-07))
t = m.tidy()
out = {'n': int(m._N), 'n_ham': int(len(df)), 'kr_pay_ham': float(df.kr.mean()), 'kr_pay': float(df.kr.mean()), 'telafi_ort': float(df.telafi.mean()),
       'katsayi': {v: {'b': float(t.loc[v,'Estimate']), 'se': float(t.loc[v,'Std. Error']), 'p': float(t.loc[v,'Pr(>|t|)']), 'ci':[float(t.loc[v,'2.5%']), float(t.loc[v,'97.5%'])]} for v in ['aracili','kurumlar','gec_log']}}
json.dump(out, open(KOK/'cikti'/'saglamlik_R6.json','w'), indent=1); print(out)
