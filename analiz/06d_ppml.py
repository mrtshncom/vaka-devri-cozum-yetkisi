# -*- coding: utf-8 -*-
"""Carpimsal (goreli) olcekte saglamlik: yuksek boyutlu sabit etkili Poisson sozde en cok olabilirlik (PPML) tahmini.
(1) Ana model M2'nin PPML karsiligi, (2) H3 carpim terimlerinin PPML karsiligi. Katsayilar log goreli olasilik farkidir,
exp(b) - 1 goreli degisimi verir. Tumu sifir olan sabit etki hucreleri tahminden duser (ayrisma): dusen kayit sayisi 'n_ayrisma'
alanindadir. (3) Orneklem farkini islev biciminden ayirmak icin ayni kurgular PPML'nin tahmin ornekleminde dogrusal olasilik
modeliyle yeniden tahmin edilir ('dom_M2', 'dom_M3'). (4) 'olcek_beklenen': sabit bir goreli farkin egilimle olceklenmesinden
beklenen mutlak carpim buyuklugu (M2 PPML goreli farki x onceki yil telafi oraninin standart sapmasi), yaklasik bir karsilastirma degeridir.
Girdi ve cikti: cikti/sonuclar.json ('ppml' alani)."""
import json, warnings, time, gc, numpy as np, pyfixest as pf
warnings.filterwarnings('ignore')
from ortak import KOK, ANA, oku, hazirla, FE, KONT, tid, fe, DEMEAN, temiz
t0 = time.time()
R = json.load(open(KOK/'cikti'/'sonuclar.json'))
A = hazirla(oku(ANA))
P = {}
def ayni_orneklem(m, f, adlar):
    """PPML'nin tahmin ornekleminde (ayrisan hucreler cikarildiktan sonra) ayni kurguyla dogrusal olasilik modeli."""
    D = m._data; assert len(D) == m._N
    o = tid(fe(f, D), adlar); o['telafi_ort'] = float(D.telafi.mean())
    return o
F2 = f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}'
m = pf.fepois(F2, data=A, vcov={'CRV1': 'sirket'}, demeaner=DEMEAN)
P['M2'] = tid(m, ['aracili', 'kurumlar', 'gec_log']); P['M2']['n_ayrisma'] = int(m.n_separation_na)
P['dom_M2'] = ayni_orneklem(m, F2, ['aracili', 'kurumlar', 'gec_log']); del m; gc.collect(); print('PPML M2', time.time()-t0, flush=True)
H = A[A.onceki_telafi.notna()].copy(); del A
w = H.onceki_telafi; H['z_yetki'] = (w - w.mean())/w.std()
H['ar_z'] = H.aracili*H.z_yetki; H['ku_z'] = H.kurumlar*H.z_yetki; H['ge_z'] = H.gec_log*H.z_yetki
F3 = f'telafi ~ aracili + kurumlar + gec_log + ar_z + ku_z + ge_z + {KONT} | {FE}'; G3 = ['aracili', 'kurumlar', 'gec_log', 'ar_z', 'ku_z', 'ge_z']
m = pf.fepois(F3, data=H, vcov={'CRV1': 'sirket'}, demeaner=DEMEAN)
P['M3'] = tid(m, G3); P['M3']['n_ayrisma'] = int(m.n_separation_na); P['M3']['n_h3'] = int(len(H))
P['dom_M3'] = ayni_orneklem(m, F3, G3); del m; gc.collect(); print('PPML M3', time.time()-t0, flush=True)
for k in ('M2', 'M3'):
    for v, x in P[k].items():
        if isinstance(x, dict): x['goreli'] = float(np.exp(x['b']) - 1)
ss = float(w.std())   # goreli fark exp(b) - 1 sabitken, taban orani 1 SS arttiginda mutlak farkta beklenen degisim
P['olcek_beklenen'] = {'onceki_ss': ss, 'ar_z': P['M2']['aracili']['goreli']*ss, 'ku_z': P['M2']['kurumlar']['goreli']*ss, 'ge_z': P['M2']['gec_log']['goreli']*ss}
R['ppml'] = P
json.dump(temiz(R), open(KOK/'cikti'/'sonuclar.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(P, indent=1))
