# -*- coding: utf-8 -*-
"""06 ve 06b betiklerinin ortak islevleri: veri okuma, degisken uretimi, model sarmalayicisi."""
import pandas as pd, numpy as np, pyfixest as pf, duckdb, pathlib
from pandas.tseries.holiday import USFederalHolidayCalendar
KOK = pathlib.Path(__file__).resolve().parent.parent
TOHUM = 20261126
def oku(kosul):
    """Satir sirasi sikayet numarasina gore sabitlenir: rastgele alt orneklemler ve tercil siralamasi her calistirmada ayni olur."""
    return duckdb.sql(f"select * from '{KOK/'veri'/'analiz.parquet'}' where {kosul} order by cast(id as bigint)").df().reset_index(drop=True)
def hazirla(df):
    df['aracili'] = (df.yol=='Aracılı').astype('int8'); df['kurumlar'] = (df.yol=='Kurumlar arası').astype('int8')
    df['gec_log'] = np.log1p(df.gecikme.clip(upper=60))
    kat = pd.cut(df.gecikme, [-1,0,1,3,7,10**6], labels=['g0','g1','g2_3','g4_7','g8p'])
    for k in ['g1','g2_3','g4_7','g8p']: df[k] = (kat==k).astype('int8')
    df['urun_konu'] = df.urun_ailesi+'|'+df.konu
    hol = set(USFederalHolidayCalendar().holidays('2017-01-01','2026-12-31').date)
    gun = {d: int(any((pd.Timestamp(d)+pd.Timedelta(days=k)).date() in hol for k in (0,1,2))) for d in set(df.dr)}
    df['tatil_yakin'] = df.dr.map(gun).astype('int8')
    for c in ['sirket','urun_konu','eyalet','ay','alt_urun','urun_ailesi']: df[c] = df[c].astype('category')
    df['sirket_yil'] = (df.sirket.astype(str)+'|'+df.yil.astype(str)).astype('category')
    return df
FE = 'sirket + urun_konu + eyalet + ay + hgun'
KONT = 'yasli + asker'
def tid(m, adlar):
    t = m.tidy(); out = {}
    for a in adlar:
        if a in t.index:
            r = t.loc[a]; out[a] = {'b': float(r['Estimate']), 'se': float(r['Std. Error']), 'p': float(r['Pr(>|t|)']), 'ci': [float(r['2.5%']), float(r['97.5%'])]}
    out['_n'] = int(m._N); out['_r2'] = float(m._r2) if m._r2 is not None else None
    try: out['_r2_within'] = float(m._r2_within)
    except Exception: pass
    return out
def fe(f, d, v=None):
    return pf.feols(f, data=d, vcov=v or {'CRV1':'sirket'})
