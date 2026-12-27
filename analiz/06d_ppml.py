# -*- coding: utf-8 -*-
"""Carpimsal (goreli) olcekte saglamlik: yuksek boyutlu sabit etkili Poisson sozde en cok olabilirlik (PPML) tahmini.
(1) Ana model M2'nin PPML karsiligi, (2) H3 carpim terimlerinin PPML karsiligi. Katsayilar log goreli olasilik farkidir,
exp(b) - 1 goreli degisimi verir. Tumu sifir olan sabit etki hucreleri tahminden duser (ayrisma).
Girdi ve cikti: cikti/sonuclar.json ('ppml' alani)."""
import json, warnings, time, numpy as np, pyfixest as pf
warnings.filterwarnings('ignore')
from ortak import KOK, ANA, oku, hazirla, FE, KONT, tid, DEMEAN, temiz
t0 = time.time()
R = json.load(open(KOK/'cikti'/'sonuclar.json'))
A = hazirla(oku(ANA))
P = {}
m = pf.fepois(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', data=A, vcov={'CRV1': 'sirket'}, demeaner=DEMEAN)
P['M2'] = tid(m, ['aracili', 'kurumlar', 'gec_log']); print('PPML M2', time.time()-t0, flush=True)
H = A[A.onceki_telafi.notna()].copy(); del A
w = H.onceki_telafi; H['z_yetki'] = (w - w.mean())/w.std()
H['ar_z'] = H.aracili*H.z_yetki; H['ku_z'] = H.kurumlar*H.z_yetki; H['ge_z'] = H.gec_log*H.z_yetki
m = pf.fepois(f'telafi ~ aracili + kurumlar + gec_log + ar_z + ku_z + ge_z + {KONT} | {FE}', data=H, vcov={'CRV1': 'sirket'}, demeaner=DEMEAN)
P['M3'] = tid(m, ['aracili', 'kurumlar', 'gec_log', 'ar_z', 'ku_z', 'ge_z']); print('PPML M3', time.time()-t0, flush=True)
for k in P:
    for v, x in P[k].items():
        if isinstance(x, dict): x['goreli'] = float(np.exp(x['b']) - 1)
R['ppml'] = P
json.dump(temiz(R), open(KOK/'cikti'/'sonuclar.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(P, indent=1))
