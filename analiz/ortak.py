# -*- coding: utf-8 -*-
"""06, 06b, 06c ve 06d betiklerinin ortak islevleri: veri okuma, degisken uretimi, model sarmalayicisi.
Sabit etkiler tum modellerde ardisik izdusum yontemiyle (MapDemeaner) arindirilir."""
import pandas as pd, numpy as np, pyfixest as pf, duckdb, pathlib, math
from pandas.tseries.holiday import USFederalHolidayCalendar
KOK = pathlib.Path(__file__).resolve().parent.parent
TOHUM = 20261126
def temiz(o):
    """NaN ve sonsuz sayilari null yapar: JSON standardina uygun cikti. Ornek: IV ve PPML modellerinde R2 tanimsizdir."""
    if isinstance(o, dict): return {k: temiz(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [temiz(v) for v in o]
    if isinstance(o, float) and not math.isfinite(o): return None
    return o
ANA = "urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','')"
def oku(kosul):
    """Satir sirasi sikayet numarasina gore sabitlenir: rastgele alt orneklemler ve tercil siralamasi her calistirmada ayni olur."""
    return duckdb.sql(f"select * from '{KOK/'veri'/'analiz.parquet'}' where {kosul} order by cast(id as bigint)").df().reset_index(drop=True)
def hazirla(df):
    df['aracili'] = (df.yol=='Aracılı').astype('int8'); df['kurumlar'] = (df.yol=='Kurumlar arası').astype('int8')
    for ad, k in [('telefon', 'Phone'), ('posta', 'Postal mail'), ('faks', 'Fax'), ('eposta', 'Email')]:
        df[ad] = (df.kanal==k).astype('int8')
    df['parasal_olmayan'] = (df.telafi - df.parasal).astype('int8')
    df['gec_log'] = np.log1p(df.gecikme.clip(lower=0, upper=60))   # 0-60 gun araligina kirpilir
    kat = pd.cut(df.gecikme.clip(lower=0), [-1,0,1,3,7,10**6], labels=['g0','g1','g2_3','g4_7','g8p'])
    for k in ['g1','g2_3','g4_7','g8p']: df[k] = (kat==k).astype('int8')
    df['urun_konu'] = df.urun_ailesi+'|'+df.konu
    df['eyalet'] = df.eyalet.fillna('').replace('', 'Bilinmiyor')            # eyalet bilgisi bos kayitlar ayri kategori
    df['zip3'] = df.zip3.fillna('').replace('', 'Bilinmiyor')
    df['alt_uk'] = df.urun_ailesi+'|'+df.alt_urun.fillna('-')+'|'+df.konu+'|'+df.alt_konu.fillna('-')
    hol = set(USFederalHolidayCalendar().holidays('2017-01-01','2026-12-31').date)
    gun = {d: int(any((pd.Timestamp(d)+pd.Timedelta(days=k)).date() in hol for k in (0,1,2))) for d in set(df.dr)}
    df['tatil_yakin'] = df.dr.map(gun).astype('int8')
    df['kuyruk'] = np.log((df.n_gun - df.n_fg).clip(lower=1))                 # CFPB'ye ayni gun gelen, odak sirket disindaki sikayetler
    df['dr_kod'] = pd.factorize(df.dr)[0]
    for c in ['sirket','urun_konu','eyalet','ay','alt_urun','urun_ailesi','zip3','alt_uk']: df[c] = df[c].astype('category')
    df['sirket_yil'] = (df.sirket.astype(str)+'|'+df.yil.astype(str)).astype('category')
    return df
FE = 'sirket_yil + urun_konu + eyalet + ay + hgun'      # ana kurgu: sirket x yil sabiti
FE_S = 'sirket + urun_konu + eyalet + ay + hgun'        # karsilastirma: sirket sabiti (ilk taslak kurgusu)
KONT = 'yasli + asker'
def tid(m, adlar):
    t = m.tidy(); out = {}
    for a in adlar:
        if a in t.index:
            r = t.loc[a]; out[a] = {'b': float(r['Estimate']), 'se': float(r['Std. Error']), 'p': float(r['Pr(>|t|)']), 'ci': [float(r['2.5%']), float(r['97.5%'])]}
    out['_n'] = int(m._N); out['_r2'] = float(m._r2) if getattr(m, '_r2', None) is not None else None
    try: out['_r2_within'] = float(m._r2_within)
    except Exception: pass
    return out
DEMEAN = pf.MapDemeaner(fixef_tol=1e-07)   # ardisik izdusum (alternating projections), Gaure (2013)
def fe(f, d, v=None):
    return pf.feols(f, data=d, vcov=v or {'CRV1':'sirket'}, demeaner=DEMEAN)
