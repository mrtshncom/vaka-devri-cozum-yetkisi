# -*- coding: utf-8 -*-
"""2x2 temsilci duzeyi senaryo deneyi icin Monte Carlo guc simulasyonu (deney protokolu, Ek-5).
Bu betik VARSAYIMSAL oranlarla calisir. Uretilen sayilar gozlenmis veri degildir, yalnizca orneklem planlamasina yarar.
Katilimcilar musteri temsilcisi rolundedir. Birincil sonuc: devredilen vakada telafi onayi (0/1).
Kosullar: A = devredilen vaka bilgisinin eksiksizligi (0 = kodlanmis ozet, 1 = yapilandirilmis tam anlati),
          B = temsilcinin iadeyi dogrudan onaylama yetkisi (0 = ust onay gerekir, 1 = dogrudan onay).
Birincil sinama: dogrusal olasilik olceginde carpim terimi (fark icinde fark) = (p11 - p01) - (p10 - p00), cift yonlu alfa = 0,05.
Ikincil sinama: lojistik olcekte carpim terimi (log-odds farki), analitik guc.
Cikti: cikti/guc_simulasyonu.json"""
import numpy as np, json, pathlib
from scipy import stats
KOK = pathlib.Path(__file__).resolve().parent.parent
TOHUM = 20261126; TEKRAR = 20000; ALFA = 0.05
rng = np.random.default_rng(TOHUM)
# Varsayimsal senaryolar: p00 taban onay orani, ana etkiler ve carpim terimi (oran olarak)
# 'idari_kalibrasyon': carpim terimi idari verideki dusuk ve yuksek tercil farkinin buyuklugunde (dusuk tercil -0,07, yuksek tercil -3,32, fark yaklasik 3,2, varsayim 3,3 yuzde puan, cikti/sonuclar.json terc)
SENARYO = {
    'temel':             {'p00': 0.30, 'A': 0.10, 'B': 0.10, 'AB': 0.10},
    'kucuk_etkilesim':   {'p00': 0.30, 'A': 0.10, 'B': 0.10, 'AB': 0.08},
    'buyuk_etkilesim':   {'p00': 0.30, 'A': 0.10, 'B': 0.10, 'AB': 0.12},
    'dusuk_taban':       {'p00': 0.15, 'A': 0.08, 'B': 0.08, 'AB': 0.08},
    'idari_kalibrasyon': {'p00': 0.30, 'A': 0.02, 'B': 0.10, 'AB': 0.033},
}
NLER = list(range(100, 2001, 50)) + list(range(2250, 10001, 250))
def oranlar(s):
    p00 = s['p00']; p10 = p00+s['A']; p01 = p00+s['B']; p11 = p00+s['A']+s['B']+s['AB']
    return np.array([p00, p10, p01, p11])
def guc_sim(p, n):
    k = rng.binomial(n, p, size=(TEKRAR, 4)); ph = k/n
    did = (ph[:,3]-ph[:,2]) - (ph[:,1]-ph[:,0])
    se = np.sqrt((ph*(1-ph)/n).sum(1)); se[se == 0] = np.nan
    z = did/se; red = np.abs(z) > stats.norm.ppf(1-ALFA/2)
    a = ((ph[:,1]-ph[:,0])+(ph[:,3]-ph[:,2]))/2; b = ((ph[:,2]-ph[:,0])+(ph[:,3]-ph[:,1]))/2
    se_ab = se/2
    return {'etkilesim': float(np.nanmean(red)), 'A_ana': float(np.nanmean(np.abs(a/se_ab) > 1.96)), 'B_ana': float(np.nanmean(np.abs(b/se_ab) > 1.96))}
def guc_analitik(p, n):
    did = (p[3]-p[2])-(p[1]-p[0]); se = np.sqrt((p*(1-p)/n).sum()); z = abs(did)/se; c = stats.norm.ppf(1-ALFA/2)
    return float(stats.norm.sf(c-z) + stats.norm.cdf(-c-z))
def n_analitik(p, guc, olcek='dom'):
    """Hucre basina gereken n: dom = oran farki olcegi, lojit = log-odds olcegi (delta yontemi)."""
    c = stats.norm.ppf(1-ALFA/2) + stats.norm.ppf(guc)
    if olcek == 'dom':
        d = (p[3]-p[2])-(p[1]-p[0]); v = (p*(1-p)).sum()
    else:
        lo = np.log(p/(1-p)); d = (lo[3]-lo[2])-(lo[1]-lo[0]); v = (1/(p*(1-p))).sum()
    return float(c*c*v/(d*d)), float(d)
S = {'not': 'Varsayimsal oranlar. Gozlenmis veri degildir.', 'tohum': TOHUM, 'tekrar': TEKRAR, 'alfa': ALFA, 'senaryolar': {}}
for ad, s in SENARYO.items():
    p = oranlar(s); satir = []
    for n in NLER:
        g = guc_sim(p, n); g['analitik_etkilesim'] = guc_analitik(p, n); g['n_hucre'] = n; g['n_toplam'] = 4*n; satir.append(g)
    esik = next((r['n_hucre'] for r in satir if r['etkilesim'] >= 0.80), None)
    esik90 = next((r['n_hucre'] for r in satir if r['etkilesim'] >= 0.90), None)
    n80, d = n_analitik(p, 0.80); n90, _ = n_analitik(p, 0.90); l80, dl = n_analitik(p, 0.80, 'lojit')
    S['senaryolar'][ad] = {'varsayim': s, 'hucre_oranlari': p.tolist(), 'guc': satir, 'n_hucre_80': esik, 'n_hucre_90': esik90,
                           'n_analitik_80': n80, 'n_analitik_90': n90, 'lojit_carpim': dl, 'n_lojit_80': l80}
    print(ad, p.round(3), '80%:', esik, '90%:', esik90, 'analitik', round(n80), round(n90), 'lojit', round(dl, 3), round(l80))
json.dump(S, open(KOK/'cikti'/'guc_simulasyonu.json', 'w'), ensure_ascii=False, indent=1)
