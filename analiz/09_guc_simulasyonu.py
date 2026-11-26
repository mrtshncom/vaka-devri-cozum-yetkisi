# -*- coding: utf-8 -*-
"""2x2 senaryo deneyi icin Monte Carlo guc simulasyonu (deney protokolu, Ek E5).
Bu betik VARSAYIMSAL oranlarla calisir. Uretilen sayilar gozlenmis veri degildir, yalnizca orneklem
planlamasina yarar. Birincil sonuc: baska kanaldan yeniden basvurma secimi (0/1).
Kosullar: A = vaka bilgisi aktarimi (0/1), B = temsilcinin dogrudan onay yetkisi (0/1).
Birincil sinama: etkilesim (fark icinde fark) = (p11 - p01) - (p10 - p00), cift yonlu alfa = 0,05.
Cikti: cikti/guc_simulasyonu.json"""
import numpy as np, json, pathlib
from scipy import stats
KOK = pathlib.Path(__file__).resolve().parent.parent
TOHUM = 20261126; TEKRAR = 20000; ALFA = 0.05
rng = np.random.default_rng(TOHUM)
# Varsayimsal senaryolar: p00 (bilgi yok, yetki yok) taban orani, ana etkiler ve etkilesim yuzde puan
SENARYO = {
    'temel':        {'p00': 0.50, 'A': -0.10, 'B': -0.10, 'AB': -0.10},
    'kucuk_etkilesim': {'p00': 0.50, 'A': -0.10, 'B': -0.10, 'AB': -0.08},
    'buyuk_etkilesim': {'p00': 0.50, 'A': -0.10, 'B': -0.10, 'AB': -0.12},
    'dusuk_taban':  {'p00': 0.35, 'A': -0.08, 'B': -0.08, 'AB': -0.08},
}
NLER = list(range(100, 2001, 50))
def oranlar(s):
    p00 = s['p00']; p10 = p00+s['A']; p01 = p00+s['B']; p11 = p00+s['A']+s['B']+s['AB']
    return np.array([p00, p10, p01, p11])
def guc_sim(p, n):
    k = rng.binomial(n, p, size=(TEKRAR, 4)); ph = k/n
    did = (ph[:,3]-ph[:,2]) - (ph[:,1]-ph[:,0])
    se = np.sqrt((ph*(1-ph)/n).sum(1)); se[se == 0] = np.nan
    z = did/se; red = np.abs(z) > stats.norm.ppf(1-ALFA/2)
    # ana etkiler (ortalama ana etki, iki duzeyin ortalamasi)
    a = ((ph[:,1]-ph[:,0])+(ph[:,3]-ph[:,2]))/2; b = ((ph[:,2]-ph[:,0])+(ph[:,3]-ph[:,1]))/2
    se_ab = se/2
    return {'etkilesim': float(np.nanmean(red)), 'A_ana': float(np.nanmean(np.abs(a/se_ab) > 1.96)), 'B_ana': float(np.nanmean(np.abs(b/se_ab) > 1.96))}
def guc_analitik(p, n):
    did = (p[3]-p[2])-(p[1]-p[0]); se = np.sqrt((p*(1-p)/n).sum()); z = abs(did)/se; c = stats.norm.ppf(1-ALFA/2)
    return float(stats.norm.sf(c-z) + stats.norm.cdf(-c-z))
S = {'not': 'Varsayimsal oranlar. Gozlenmis veri degildir.', 'tohum': TOHUM, 'tekrar': TEKRAR, 'alfa': ALFA, 'senaryolar': {}}
for ad, s in SENARYO.items():
    p = oranlar(s); satir = []
    for n in NLER:
        g = guc_sim(p, n); g['analitik_etkilesim'] = guc_analitik(p, n); g['n_hucre'] = n; g['n_toplam'] = 4*n; satir.append(g)
    esik = next((r['n_hucre'] for r in satir if r['etkilesim'] >= 0.80), None)
    esik90 = next((r['n_hucre'] for r in satir if r['etkilesim'] >= 0.90), None)
    S['senaryolar'][ad] = {'varsayim': s, 'hucre_oranlari': p.tolist(), 'guc': satir, 'n_hucre_80': esik, 'n_hucre_90': esik90}
    print(ad, p.round(2), '80% icin hucre basina n =', esik, '90% icin =', esik90)
json.dump(S, open(KOK/'cikti'/'guc_simulasyonu.json', 'w'), ensure_ascii=False, indent=1)
