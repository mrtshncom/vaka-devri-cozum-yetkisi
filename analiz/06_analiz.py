# -*- coding: utf-8 -*-
"""Ana analizler: betimsel tablolar, dogrusal olasilik modelleri (yuksek boyutlu sabit etkiler),
arac degisken tahmini, Oster duyarlilik siniri ve saglamlik kontrolleri R1-R5.
Cikti: cikti/sonuclar_ara.json (06b bu dosyayi tamamlar)"""
import pandas as pd, numpy as np, json, warnings, time, gc
warnings.filterwarnings('ignore')
from ortak import KOK, TOHUM, oku, hazirla, FE, KONT, tid, fe
R = {}
t0 = time.time()
# ---------------- Ana orneklem
A = hazirla(oku("urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','')"))
R['orneklem'] = {'n': len(A), 'sirket': int(A.sirket.nunique()), 'konu': int(A.urun_konu.nunique()), 'eyalet': int(A.eyalet.nunique()), 'ay': int(A.ay.nunique()),
                 'bas': str(A.dr.min()), 'son': str(A.dr.max())}
# Betimsel (Tablo 2)
def bet(g):
    return {'n': int(len(g)), 'telafi': float(g.telafi.mean()), 'parasal': float(g.parasal.mean()), 'gec_ort': float(g.gecikme.mean()),
            'gec_med': float(g.gecikme.median()), 'gec_1p': float((g.gecikme>=1).mean()), 'gec_8p': float((g.gecikme>=8).mean()), 'yasli': float(g.yasli.mean()), 'asker': float(g.asker.mean())}
R['betimsel_yol'] = {k: bet(g) for k, g in A.groupby('yol', observed=True)}; R['betimsel_yol']['Toplam'] = bet(A)
R['kanal_dagilim'] = A.kanal.value_counts().to_dict()
R['betimsel_urun'] = {k: dict(bet(g), aracili=float(g.aracili.mean()), kurumlar=float(g.kurumlar.mean())) for k, g in A.groupby('urun_ailesi', observed=True)}
# Zamaninda yanit orneklemi
Z = hazirla(oku("urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','')"))
R['betimsel_zamaninda'] = {k: {'n': int(len(g)), 'zamaninda': float(g.zamaninda.mean())} for k, g in Z.groupby('yol', observed=True)}
R['betimsel_zamaninda']['Toplam'] = {'n': len(Z), 'zamaninda': float(Z.zamaninda.mean())}
# ---------------- Ana modeller (Tablo 3)
G = ['aracili','kurumlar','gec_log','g1','g2_3','g4_7','g8p','yasli','asker']
M = {}
M['M1'] = tid(fe(f'telafi ~ aracili + kurumlar + {KONT} | {FE}', A), G)
M['M2'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A), G)
M['M2k'] = tid(fe(f'telafi ~ aracili + kurumlar + g1 + g2_3 + g4_7 + g8p + {KONT} | {FE}', A), G)
M['M4'] = tid(fe(f'parasal ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A), G)
M['M5'] = tid(fe(f'zamaninda ~ aracili + kurumlar + gec_log + {KONT} | {FE}', Z), G)
del Z; gc.collect()
# H3: sirketin onceki yil telafi egilimi
H = A[A.onceki_telafi.notna()].copy()
w = H.onceki_telafi; H['z_yetki'] = (w - w.mean())/w.std()
R['h3_orneklem'] = {'n': len(H), 'sirket': int(H.sirket.nunique()), 'onceki_ort': float(w.mean()), 'onceki_ss': float(w.std()),
                    'onceki_p25': float(w.quantile(.25)), 'onceki_p75': float(w.quantile(.75))}
H['ar_z'] = H.aracili*H.z_yetki; H['ku_z'] = H.kurumlar*H.z_yetki; H['ge_z'] = H.gec_log*H.z_yetki
G3 = G + ['z_yetki','ar_z','ku_z','ge_z']
M['M3a'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + z_yetki + ar_z + ku_z + ge_z + {KONT} | {FE}', H), G3)
M['M3b'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + ar_z + ku_z + ge_z + {KONT} | sirket_yil + urun_konu + eyalet + ay + hgun', H), G3)
# tercillere gore yol farki (Sekil 3)
H['terc'] = pd.qcut(H.groupby('sirket_yil', observed=True).onceki_telafi.transform('first').rank(method='first'), 3, labels=['Düşük','Orta','Yüksek'])
M['terc'] = {}
for k, g in H.groupby('terc', observed=True):
    M['terc'][str(k)] = dict(tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', g), G), telafi_ort=float(g.telafi.mean()), onceki_ort=float(g.onceki_telafi.mean()))
R['modeller'] = M
del H; gc.collect()
print('ana modeller', time.time()-t0, flush=True)
# ---------------- Icsellik (Tablo 4)
E = {}
S = A[A.yol!='Doğrudan'].copy()
fs = fe(f'gec_log ~ tatil_yakin + kurumlar + {KONT} | {FE}', S); E['ilk_asama'] = tid(fs, ['tatil_yakin']); E['ilk_asama']['F'] = float(fs.tidy().loc['tatil_yakin','t value']**2)
E['indirgenmis'] = tid(fe(f'telafi ~ tatil_yakin + kurumlar + {KONT} | {FE}', S), ['tatil_yakin'])
E['iv'] = tid(fe(f'telafi ~ kurumlar + {KONT} | {FE} | gec_log ~ tatil_yakin', S), ['gec_log','kurumlar'])
E['ols_ayni_orneklem'] = tid(fe(f'telafi ~ gec_log + kurumlar + {KONT} | {FE}', S), ['gec_log','kurumlar'])
E['iv_orneklem_n'] = len(S)
# Oster delta: kisitli model yalnizca ay ve gun sabit etkisi, tam model M1
def oster(b0, r0, b1, r1, rmax):
    return b1*(r1-r0)/((b0-b1)*(rmax-r1)) if (b0-b1)!=0 else None
m0 = fe('telafi ~ aracili + kurumlar | ay + hgun', A); m1 = fe(f'telafi ~ aracili + kurumlar + {KONT} | {FE}', A)
E['oster'] = {}
for v in ['aracili','kurumlar']:
    b0, b1 = float(m0.coef()[v]), float(m1.coef()[v]); r0, r1 = float(m0._r2), float(m1._r2)
    E['oster'][v] = {'b_kisitli': b0, 'r2_kisitli': r0, 'b_tam': b1, 'r2_tam': r1, 'rmax': min(1, 1.3*r1), 'delta': oster(b0, r0, b1, r1, min(1, 1.3*r1))}
# hucre ici karsilastirma: sirket x urun-konu x ay
A['hucre'] = (A.sirket.astype(str)+'|'+A.urun_konu.astype(str)+'|'+A.ay.astype(str))
hh = A.groupby('hucre').yol.transform('nunique'); C = A[hh>1].copy(); C['hucre'] = C.hucre.astype('category')
E['hucre'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | hucre + eyalet + hgun', C), G); E['hucre']['_hucre_n'] = int(C.hucre.nunique())
R['icsellik'] = E
del S, C, hh; A.drop(columns=['hucre'], inplace=True); gc.collect()
json.dump(R, open(KOK/'cikti'/'sonuclar_ara.json','w'), ensure_ascii=False, indent=1, default=float)
print('icsellik', time.time()-t0, flush=True)
# ---------------- Saglamlik (Ek Tablo)
SG = {}
print('R1 basliyor', flush=True)
SG['R1_sirket_yil_FE'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | sirket_yil + urun_konu + eyalet + ay + hgun', A), G)
SG['R2_iki_yonlu_kume'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A, {'CRV1':'sirket+ay'}), G)
buyuk5 = A.sirket.value_counts().index[:5]
SG['R3_ilk5_sirket_haric'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A[~A.sirket.isin(buyuk5)]), G)
SG['R3_ilk5_adlar'] = [str(x) for x in buyuk5]
for ad, (b, s) in {'R4_2017_2020': ('2017-04-24','2020-12-31'), 'R4_2021_2024': ('2021-01-01','2024-12-31'), 'R4_2025_2026': ('2025-01-01','2026-06-30')}.items():
    d = A[(A.dr>=pd.Timestamp(b)) & (A.dr<=pd.Timestamp(s))]
    SG[ad] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', d), G)
SG['R5_gecikme_ust1_haric'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A[A.gecikme<=A.gecikme.quantile(.99)]), G)
# R6 (kredi raporlama dahil) bellek nedeniyle 07_kredi_raporlama.py dosyasinda ayri hesaplanir
R['saglamlik'] = SG
json.dump(R, open(KOK/'cikti'/'sonuclar_ara.json','w'), ensure_ascii=False, indent=1, default=float)
print('06 bitti', time.time()-t0, flush=True)
