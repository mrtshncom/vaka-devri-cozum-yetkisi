# -*- coding: utf-8 -*-
"""Ek saglamlik kontrolleri: R7 lojistik regresyon ortalama marjinal etkileri (analitik delta yontemi),
R8 alt orneklem buyuklugune gore katsayi kararliligi, urun ailelerine gore yol farki ve
Benjamini-Hochberg coklu sinama duzeltmesi. Girdi: cikti/sonuclar_ara.json  Cikti: cikti/sonuclar.json"""
import pandas as pd, numpy as np, json, warnings, time, gc
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from scipy import stats
warnings.filterwarnings('ignore')
from ortak import KOK, TOHUM, oku, hazirla, FE, KONT, tid, fe
t0 = time.time()
R = json.load(open(KOK/'cikti'/'sonuclar_ara.json'))
SG = R['saglamlik']
A = hazirla(oku("urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','')"))
G = ['aracili','kurumlar','gec_log']
# ---------------- R7: lojistik regresyon, yuzde 10 rastgele alt orneklem
L = A.sample(frac=0.10, random_state=TOHUM)
top = L.sirket.value_counts().index[:50]
sk = np.where(L.sirket.isin(top), L.sirket.astype(str), 'Diğer')
X = pd.concat([L[['aracili','kurumlar','gec_log','yasli','asker']].astype('float64').reset_index(drop=True),
               pd.get_dummies(pd.DataFrame({'uk': L.urun_konu.astype(str).values, 'yil': L.yil.astype(str).values, 'sk': sk}),
                              columns=['uk','yil','sk'], drop_first=True, dtype='float64')], axis=1)
X = X.loc[:, X.std() > 0]; X.insert(0, 'const', 1.0)
y = L.telafi.astype('float64').values; grp = L.sirket.cat.codes.values
lg = sm.Logit(y, X).fit(disp=0, maxiter=300, cov_type='cluster', cov_kwds={'groups': grp})
b = lg.params.values; V = lg.cov_params().values; Xa = X.values
p = 1/(1+np.exp(-Xa@b)); f = p*(1-p); fp = f*(1-2*p)
R7 = {}
for v in G:
    j = list(X.columns).index(v)
    ame = b[j]*f.mean()
    g = b[j]*(fp[:, None]*Xa).mean(0); g[j] += f.mean()      # d AME / d beta
    se = float(np.sqrt(g@V@g)); z = ame/se
    R7[v] = {'b': float(ame), 'se': se, 'p': float(2*stats.norm.sf(abs(z))), 'ci': [float(ame-1.96*se), float(ame+1.96*se)]}
SG['R7_lojit_AME'] = R7; SG['R7_n'] = int(len(L)); SG['R7_sutun'] = int(X.shape[1])
del L, X, Xa, lg, p, f, fp; gc.collect(); print('R7 tamam', time.time()-t0, flush=True)
# ---------------- R8: veri miktari, her oran icin 20 tekrar
rng = np.random.default_rng(TOHUM); ST = {}
for q in [0.01, 0.05, 0.10, 0.25, 0.50]:
    kay = []
    for i in range(20):
        d = A.sample(frac=q, random_state=int(rng.integers(1e9)))
        c = fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', d).coef()
        kay.append([c.get(a, np.nan) for a in G]); del d
    k = np.array(kay)
    ST[str(q)] = {'n': int(len(A)*q), 'ort': np.nanmean(k, 0).tolist(), 'ss': np.nanstd(k, 0, ddof=1).tolist(),
                  'p2_5': np.nanpercentile(k, 2.5, 0).tolist(), 'p97_5': np.nanpercentile(k, 97.5, 0).tolist(),
                  'isaret_negatif_pay': (k < 0).mean(0).tolist()}
    gc.collect(); print('R8', q, time.time()-t0, flush=True)
SG['R8_veri_miktari'] = ST
R['saglamlik'] = SG
# ---------------- urun ailelerine gore yol farki (Ek)
R['urun_heterojen'] = {}
for k, g in A.groupby('urun_ailesi', observed=True):
    if len(g) < 20000: continue
    R['urun_heterojen'][str(k)] = dict(tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', g), G), telafi_ort=float(g.telafi.mean()))
# ---------------- coklu sinama (BH) ana hipotez ailesi
M = R['modeller']
ail = {'H1a_aracili': M['M2']['aracili']['p'], 'H1b_kurumlar': M['M2']['kurumlar']['p'], 'H2_gecikme': M['M2']['gec_log']['p'],
       'H3a_aracili_x_yetki': M['M3b']['ar_z']['p'], 'H3b_kurumlar_x_yetki': M['M3b']['ku_z']['p'], 'H3c_gecikme_x_yetki': M['M3b']['ge_z']['p']}
rej, padj, _, _ = multipletests(list(ail.values()), method='fdr_bh')
R['bh'] = {k: {'p': v, 'p_bh': float(q), 'red': bool(r)} for (k, v), q, r in zip(ail.items(), padj, rej)}
R['sure_06b_sn'] = time.time()-t0
json.dump(R, open(KOK/'cikti'/'sonuclar.json', 'w'), ensure_ascii=False, indent=1, default=float)
print('bitti', R['sure_06b_sn'])
