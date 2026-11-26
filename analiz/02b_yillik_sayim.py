# -*- coding: utf-8 -*-
"""Yillara gore kayit sayisi ve kredi sicili urunlerinin payi. Cikti: cikti/yillik_sayim.json"""
import duckdb, json, pathlib
KOK = pathlib.Path(__file__).resolve().parent.parent
q = f"""select year(cast("Date received" as date)) yil, count(*) n,
       avg(case when Product ilike 'Credit reporting%' then 1.0 else 0.0 end) kredi_sicili_pay
       from '{KOK/'veri'/'complaints.parquet'}' group by 1 order by 1"""
r = {str(y): {'n': n, 'kredi_sicili_pay': p} for y, n, p in duckdb.sql(q).fetchall()}
json.dump(r, open(KOK/'cikti'/'yillik_sayim.json', 'w'), ensure_ascii=False, indent=1); print(r)
