# -*- coding: utf-8 -*-
"""Ek saglamlik kontrolleri: R7 lojistik regresyon ortalama marjinal etkileri (analitik delta yontemi) ve ayni alt orneklemde
ayni kukla setiyle dogrusal olasilik modeli (R7b), R8 alt orneklem buyuklugune gore katsayi kararliligi, urun ailelerine gore
yol farki ve Benjamini-Hochberg coklu sinama duzeltmesi. Girdi: cikti/sonuclar_ara.json  Cikti: cikti/sonuclar.json"""
import pandas as pd, numpy as np, json, warnings, time, gc
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from scipy import stats
warnings.filterwarnings('ignore')
from ortak import KOK, TOHUM, ANA, oku, hazirla, FE, KONT, tid, fe, temiz
t0 = time.time()
R = json.load(open(KOK/'cikti'/'sonuclar_ara.json'))
SG = R['saglamlik']
A = hazirla(oku(ANA))
G = ['aracili','kurumlar','gec_log']
# ---------------- R7: lojistik regresyon, yuzde 10 rastgele alt orneklem, buyuk 50 sirket, urun-konu ve yil kuklalari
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
# R7b: ayni alt orneklem ve ayni kukla seti ile dogrusal olasilik modeli (islev bicimi ile sabit etki kapsamini ayirmak icin)
ols = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': grp})
SG['R7b_dom_ayni_kukla'] = {v: {'b': float(ols.params[v]), 'se': float(ols.bse[v]), 'p': float(ols.pvalues[v]),
                                'ci': [float(ols.conf_int().loc[v, 0]), float(ols.conf_int().loc[v, 1])]} for v in G}
# R7c: ayni alt orneklemde ana kurgunun tam sabitleriyle dogrusal olasilik modeli
SG['R7c_dom_tam_sabit'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', L), G)
del L, X, Xa, lg, ols, p, f, fp; gc.collect(); print('R7 tamam', time.time()-t0, flush=True)
# ---------------- R8: veri miktari, her oran icin 20 tekrar (ana kurgu)
rng = np.random.default_rng(TOHUM); ST = {}
for q in [0.01, 0.05, 0.10, 0.25, 0.50]:
    kay = []; nler = []
    for i in range(20):
        d = A.sample(frac=q, random_state=int(rng.integers(1e9)))
        m = fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', d); c = m.coef()
        kay.append([c.get(a, np.nan) for a in G]); nler.append(int(m._N)); del d
    k = np.array(kay)
    ST[str(q)] = {'n': int(len(A)*q), 'n_model_ort': float(np.mean(nler)), 'ort': np.nanmean(k, 0).tolist(), 'ss': np.nanstd(k, 0, ddof=1).tolist(),
                  'p2_5': np.nanpercentile(k, 2.5, 0).tolist(), 'p97_5': np.nanpercentile(k, 97.5, 0).tolist(),
                  'isaret_negatif_pay': (k < 0).mean(0).tolist()}
    gc.collect(); print('R8', q, time.time()-t0, flush=True)
SG['R8_veri_miktari'] = ST
R['saglamlik'] = SG
# ---------------- urun ailelerine gore yol farki (Ek), ana kurgu
R['urun_heterojen'] = {}; disarida = {}
for k, g in A.groupby('urun_ailesi', observed=True):
    if len(g) < 20000: disarida[str(k)] = int(len(g)); continue
    R['urun_heterojen'][str(k)] = dict(tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', g), G), telafi_ort=float(g.telafi.mean()),
                                       n_ham=int(len(g)), aracili_pay=float(g.aracili.mean()))
R['urun_disarida'] = disarida
# ---------------- coklu sinama (BH) ana hipotez ailesi: H1 toplam bag (M1), H2 gecikme (M2), H3 carpim terimleri (M3)
M = R['modeller']
ail = {'H1a_aracili': M['M1']['aracili']['p'], 'H1b_kurumlar': M['M1']['kurumlar']['p'], 'H2_gecikme': M['M2']['gec_log']['p'],
       'H3a_aracili_x_egilim': M['M3b']['ar_z']['p'], 'H3b_kurumlar_x_egilim': M['M3b']['ku_z']['p'], 'H3c_gecikme_x_egilim': M['M3b']['ge_z']['p']}
rej, padj, _, _ = multipletests(list(ail.values()), method='fdr_bh')
R['bh'] = {k: {'p': v, 'p_bh': float(q), 'red': bool(r)} for (k, v), q, r in zip(ail.items(), padj, rej)}
R['sure_06b_sn'] = time.time()-t0
json.dump(temiz(R), open(KOK/'cikti'/'sonuclar.json', 'w'), ensure_ascii=False, indent=1, default=float)
print('bitti', R['sure_06b_sn'])
