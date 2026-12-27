# -*- coding: utf-8 -*-
"""Ana analizler: betimsel tablolar, sirket x yil sabitli dogrusal olasilik modelleri, gecikme uzerinden aracilik ayristirmasi,
H3 duzenleyici modeli ve tercil ayrintilari, arac degisken tahmini (birlesik ve kanal ici), Oster duyarlilik siniri
(Rmax duyarliligi ile), hucre ici karsilastirma ve saglamlik kontrolleri R1-R5, R9-R12.
Cikti: cikti/sonuclar_ara.json (06b, 06c ve 06d bu dosyayi tamamlar)"""
import pandas as pd, numpy as np, json, warnings, time, gc
from scipy import stats
warnings.filterwarnings('ignore')
from ortak import KOK, TOHUM, ANA, oku, hazirla, FE, FE_S, KONT, tid, fe, temiz
R = {}
t0 = time.time()
def kaydet(): json.dump(temiz(R), open(KOK/'cikti'/'sonuclar_ara.json','w'), ensure_ascii=False, indent=1, default=float)
# ---------------- Ana orneklem
A = hazirla(oku(ANA))
R['orneklem'] = {'n': len(A), 'sirket': int(A.sirket.nunique()), 'konu': int(A.urun_konu.nunique()), 'eyalet': int(A.eyalet.nunique()), 'ay': int(A.ay.nunique()),
                 'sirket_yil': int(A.sirket_yil.nunique()), 'bas': str(A.dr.min()), 'son': str(A.dr.max()), 'eyalet_bilinmiyor': int((A.eyalet=='Bilinmiyor').sum())}
def bet(g):
    return {'n': int(len(g)), 'telafi': float(g.telafi.mean()), 'parasal': float(g.parasal.mean()), 'gec_ort': float(g.gecikme.mean()),
            'gec_med': float(g.gecikme.median()), 'gec_1p': float((g.gecikme>=1).mean()), 'gec_8p': float((g.gecikme>=8).mean()), 'yasli': float(g.yasli.mean()),
            'asker': float(g.asker.mean())}
R['betimsel_yol'] = {k: bet(g) for k, g in A.groupby('yol', observed=True)}; R['betimsel_yol']['Toplam'] = bet(A)
R['betimsel_kanal'] = {k: bet(g) for k, g in A.groupby('kanal', observed=True)}
R['kanal_dagilim'] = A.kanal.value_counts().to_dict()
R['betimsel_urun'] = {k: dict(bet(g), aracili=float(g.aracili.mean()), kurumlar=float(g.kurumlar.mean())) for k, g in A.groupby('urun_ailesi', observed=True)}
# Zamaninda yanit orneklemi (suresinde yanitsiz kayitlar dahil)
Z = hazirla(oku("urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','')"))
R['betimsel_zamaninda'] = {k: {'n': int(len(g)), 'zamaninda': float(g.zamaninda.mean())} for k, g in Z.groupby('yol', observed=True)}
R['betimsel_zamaninda']['Toplam'] = {'n': len(Z), 'zamaninda': float(Z.zamaninda.mean()), 'untimely': int((Z.yanit=='Untimely response').sum()),
                                     'zamaninda_hayir_kapanmis': int(((Z.zamaninda==0) & (Z.yanit!='Untimely response')).sum())}
# ---------------- Ana modeller (Tablo 4), sirket x yil sabiti
G = ['aracili','kurumlar','gec_log','g1','g2_3','g4_7','g8p','yasli','asker']
M = {}
M['M1'] = tid(fe(f'telafi ~ aracili + kurumlar + {KONT} | {FE}', A), G)
M['M2'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A), G)
M['M2k'] = tid(fe(f'telafi ~ aracili + kurumlar + g1 + g2_3 + g4_7 + g8p + {KONT} | {FE}', A), G)
M['M4'] = tid(fe(f'parasal ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A), G)
M['M4n'] = tid(fe(f'parasal_olmayan ~ aracili + kurumlar + gec_log + {KONT} | {FE}', A), G)
M['M4_top'] = tid(fe(f'parasal ~ aracili + kurumlar + {KONT} | {FE}', A), G)
M['M4n_top'] = tid(fe(f'parasal_olmayan ~ aracili + kurumlar + {KONT} | {FE}', A), G)
M['M5'] = tid(fe(f'zamaninda ~ aracili + kurumlar + gec_log + {KONT} | {FE}', Z), G)
M['M1_ort'] = {'telafi': float(A.telafi.mean()), 'parasal': float(A.parasal.mean()), 'parasal_olmayan': float(A.parasal_olmayan.mean()), 'zamaninda': float(Z.zamaninda.mean())}
del Z; gc.collect()
# Aracilik: yol -> gecikme (a yolu) ve gecikme -> telafi (M2). Dolayli bilesen a*b, Sobel standart hatasi.
Ma = tid(fe(f'gec_log ~ aracili + kurumlar + {KONT} | {FE}', A), G); M['Ma'] = Ma
AR = {}
for v in ['aracili', 'kurumlar']:
    a, sa = Ma[v]['b'], Ma[v]['se']; b, sb = M['M2']['gec_log']['b'], M['M2']['gec_log']['se']
    ind = a*b; se = float(np.sqrt(b*b*sa*sa + a*a*sb*sb)); z = ind/se
    AR[v] = {'toplam': M['M1'][v]['b'], 'dogrudan': M['M2'][v]['b'], 'dolayli': ind, 'dolayli_se': se, 'dolayli_p': float(2*stats.norm.sf(abs(z))),
             'dolayli_ci': [ind-1.96*se, ind+1.96*se], 'pay': ind/M['M1'][v]['b'] if M['M1'][v]['b'] else None,
             'denklik_farki': M['M1'][v]['b'] - (M['M2'][v]['b'] + ind),
             # gecikme log-dogrusal terim yerine kategorilerle (M2k) denetlendiginde toplam farktaki azalma payi
             'pay_kategorik': (M['M1'][v]['b'] - M['M2k'][v]['b'])/M['M1'][v]['b'] if M['M1'][v]['b'] else None}
R['aracilik'] = AR
print('ana modeller', time.time()-t0, flush=True); kaydet()
# ---------------- H3: sirketin onceki yil telafi egilimi
H = A[A.onceki_telafi.notna()].copy()
w = H.onceki_telafi; H['z_yetki'] = (w - w.mean())/w.std()
R['h3_orneklem'] = {'n': len(H), 'sirket': int(H.sirket.nunique()), 'onceki_ort': float(w.mean()), 'onceki_ss': float(w.std()),
                    'onceki_p25': float(w.quantile(.25)), 'onceki_p75': float(w.quantile(.75)),
                    # ana orneklemden dusen kayitlar: 2017'de alinanlar (onceki yil olcusu yok) ve onceki yil 30 sikayet esiginin altindaki sirket-yillar
                    'dusen': int(len(A) - len(H)), 'dusen_2017': int((A.onceki_telafi.isna() & (A.yil.astype(int) == 2017)).sum()),
                    'dusen_esik': int((A.onceki_telafi.isna() & (A.yil.astype(int) > 2017)).sum())}
H['ar_z'] = H.aracili*H.z_yetki; H['ku_z'] = H.kurumlar*H.z_yetki; H['ge_z'] = H.gec_log*H.z_yetki
G3 = G + ['z_yetki','ar_z','ku_z','ge_z']
F3 = f'telafi ~ aracili + kurumlar + gec_log + ar_z + ku_z + ge_z + {KONT} | {FE}'
M['M3b'] = tid(fe(F3, H), G3)
M['M3b_iki_yonlu_gun'] = tid(fe(F3, H, {'CRV1': 'sirket+dr_kod'}), G3)   # sirket + alinma gunu iki yonlu kumeleme
# tercillere gore yol farki ve tercil ayrintilari (onceki yil ortalamasi, cari yil ortalamasi, dogrudan yol ortalamasi)
# Terciller sikayet sayisi bakimindan esittir ve sirket-yil bolunmez: sirket-yillar egilime gore siralanir, birikimli sikayet payinin orta noktasi tercili belirler
sy = H.groupby('sirket_yil', observed=True).onceki_telafi.agg(['first', 'size']).sort_values('first', kind='stable')
orta = (sy['size'].cumsum() - sy['size']/2)/sy['size'].sum()
H['terc'] = H.sirket_yil.map(pd.cut(orta, [0, 1/3, 2/3, 1], labels=['Düşük','Orta','Yüksek']).astype(str))
H['terc'] = pd.Categorical(H.terc, categories=['Düşük','Orta','Yüksek'], ordered=True)
M['terc'] = {}
for k, g in H.groupby('terc', observed=True):
    x = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}', g), G)
    dg = g[g.yol=='Doğrudan']
    x.update(telafi_ort=float(g.telafi.mean()), onceki_ort=float(g.onceki_telafi.mean()), dogrudan_ort=float(dg.telafi.mean()),
             onceki_min=float(g.onceki_telafi.min()), onceki_max=float(g.onceki_telafi.max()), n_ham=int(len(g)), sirket_yil=int(g.sirket_yil.nunique()))
    for v in ['aracili', 'kurumlar']: x[f'goreli_{v}'] = x[v]['b']/x['dogrudan_ort']
    M['terc'][str(k)] = x
o, y = M['terc']['Orta']['aracili'], M['terc']['Yüksek']['aracili']
z = (o['b']-y['b'])/np.sqrt(o['se']**2 + y['se']**2); M['terc_orta_yuksek'] = {'fark': o['b']-y['b'], 'z': float(z), 'p': float(2*stats.norm.sf(abs(z)))}
# H3 saglamlik: taban etkisine karsi dusuk tercil ve %5 alti egilim disarida, birakilan urun disi (LOO) egilim
M['M3_dusuk_haric'] = tid(fe(F3, H[H.terc!='Düşük']), G3)
M['M3_5alti_haric'] = tid(fe(F3, H[H.onceki_telafi >= 0.05]), G3)
# LOO olcusu sikayetin kendi urun ailesini disarida biraktigi icin sirket x yil icinde urun ailesine gore degisir: ana terimi
# sirket x yil sabitince sogurulmaz ve modele ayrica girer (F3L). Olcu, tanimli oldugu orneklem icinde standartlastirilir.
L = H[H.onceki_telafi_loo.notna()].copy(); wl = L.onceki_telafi_loo; L['z_yetki'] = (wl - wl.mean())/wl.std()
L['ar_z'] = L.aracili*L.z_yetki; L['ku_z'] = L.kurumlar*L.z_yetki; L['ge_z'] = L.gec_log*L.z_yetki
F3L = f'telafi ~ aracili + kurumlar + gec_log + z_yetki + ar_z + ku_z + ge_z + {KONT} | {FE}'
M['M3_loo'] = tid(fe(F3L, L), G3)
M['M3_loo'].update(_rho_loo=float(np.corrcoef(L.onceki_telafi, L.onceki_telafi_loo)[0, 1]), _n_tanimli=int(len(L)), _n_tanimsiz=int(len(H) - len(L)),
                   _olcu_ort=float(wl.mean()), _olcu_ss=float(wl.std()))
R['modeller'] = M
del H, L; gc.collect(); kaydet()
print('H3', time.time()-t0, flush=True)
# ---------------- Icsellik (Tablo 5, Panel A)
E = {}
S = A[A.yol!='Doğrudan'].copy()
def arac(d, z, ek, ad):
    """Tek aracli tahmin: ilk asama (sirket kumelemeli ve sirket + gun iki yonlu kumelemeli), indirgenmis bicim, 2SLS, ayni orneklem EKK."""
    o = {}
    f1 = fe(f'gec_log ~ {z}{ek} + {KONT} | {FE}', d); o['ilk_asama'] = tid(f1, [z])
    o['ilk_asama']['F_kume'] = float(f1.tidy().loc[z, 't value']**2)                      # tek arac: kumelemeye direncli Wald F
    f2 = fe(f'gec_log ~ {z}{ek} + {KONT} | {FE}', d, {'CRV1': 'sirket+dr_kod'}); o['ilk_asama']['F_iki_yonlu'] = float(f2.tidy().loc[z, 't value']**2)
    o['ilk_asama']['se_iki_yonlu'] = float(f2.tidy().loc[z, 'Std. Error'])
    o['indirgenmis'] = tid(fe(f'telafi ~ {z}{ek} + {KONT} | {FE}', d), [z])
    o['iv'] = tid(fe(f'telafi ~ {KONT}{ek} | {FE} | gec_log ~ {z}', d), ['gec_log', 'kurumlar'])
    o['iv_iki_yonlu'] = tid(fe(f'telafi ~ {KONT}{ek} | {FE} | gec_log ~ {z}', d, {'CRV1': 'sirket+dr_kod'}), ['gec_log'])
    o['ols'] = tid(fe(f'telafi ~ gec_log{ek} + {KONT} | {FE}', d), ['gec_log', 'kurumlar'])
    o['n_ham'] = len(d); print('arac', ad, time.time()-t0, flush=True)
    return o
E['birlesik'] = arac(S, 'tatil_yakin', ' + kurumlar', 'birlesik')
E['aracili_ici'] = arac(S[S.yol=='Aracılı'], 'tatil_yakin', '', 'aracili')
E['kurumlar_ici'] = arac(S[S.yol=='Kurumlar arası'], 'tatil_yakin', '', 'kurumlar')
E['kuyruk'] = arac(S, 'kuyruk', ' + kurumlar', 'kuyruk')
# eski anahtarlar (geriye donuk uyum icin birlesik tahmin)
for k in ['ilk_asama', 'indirgenmis', 'iv']: E[k] = E['birlesik'][k]
E['ols_ayni_orneklem'] = E['birlesik']['ols']; E['iv_orneklem_n'] = len(S); E['ilk_asama']['F'] = E['birlesik']['ilk_asama']['F_kume']
# Oster delta: kisitli model yalnizca ay ve haftanin gunu sabiti. H1 icin M1 (gecikmesiz), H2 icin M2 kurgusu. R2 toplam aciklama oranidir.
# delta, Oster (2019) orantili secim kestiricisinin kapali cozumudur (hedef katsayi 0, Rmax = 1,3 x tam model R2).
# sigma_xx degiskenin kisitli modeldeki diger terimlerden, t_x tam modeldeki butun terimlerden arindirilmis varyansidir.
# delta_yaklasik dogrusal yaklasimdir ve yalnizca karsilastirma icin tutulur.
# delta_rmax: Rmax = c x tam model R2 (c = 1,3, 1,5 ve 2) ile Rmax = 1 icin ayni kestirici (duyarlilik).
def oster_yaklasik(b0, r0, b1, r1, rmax):
    return b1*(r1-r0)/((b0-b1)*(rmax-r1)) if (b0-b1)!=0 else None
def oster(b0, r0, b1, r1, rmax, syy, sxx, tx):
    a, c, d = (r1-r0)*syy, (rmax-r1)*syy, b0-b1
    pay = b1*a*tx + b1*sxx*tx*d**2 + 2*b1**2*tx*d*sxx + b1**3*(tx*sxx - tx**2)
    payda = c*d*sxx + b1*c*(sxx - tx) + b1**2*tx*d*sxx + b1**3*(tx*sxx - tx**2)
    return pay/payda if payda != 0 else None
def olc(f):      # yalnizca katsayilar ve R2 tutulur, model nesnesi bellekten birakilir
    m = fe(f, A); return {v: float(b) for v, b in m.coef().items()}, float(m._r2)
def artik_var(f):  # bagimli degiskenin model artiklarinin varyansi
    m = fe(f, A); v = float(np.var(np.asarray(m.resid()), ddof=1)); del m; gc.collect(); return v
O1 = (olc('telafi ~ aracili + kurumlar | ay + hgun'), olc(f'telafi ~ aracili + kurumlar + {KONT} | {FE}'))
O2 = (olc('telafi ~ aracili + kurumlar + gec_log | ay + hgun'), olc(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | {FE}'))
SYY = float(A.telafi.astype(float).var())
E['oster'] = {}; E['oster_m2'] = {}      # oster_m2: yol katsayilari icin gecikme denetimli kurgu (karsilastirma)
for hedef, v, diger, ((k0, r0), (k1, r1)) in [('oster','aracili','kurumlar',O1), ('oster','kurumlar','aracili',O1), ('oster','gec_log','aracili + kurumlar',O2),
                                              ('oster_m2','aracili','kurumlar + gec_log',O2), ('oster_m2','kurumlar','aracili + gec_log',O2)]:
    b0, b1, rmax = k0[v], k1[v], min(1, 1.3*r1)
    sxx, tx = artik_var(f'{v} ~ {diger} | ay + hgun'), artik_var(f'{v} ~ {diger} + {KONT} | {FE}')
    E[hedef][v] = {'b_kisitli': b0, 'r2_kisitli': r0, 'b_tam': b1, 'r2_tam': r1, 'rmax': rmax, 'sigma_yy': SYY, 'sigma_xx': sxx, 't_x': tx,
                   'delta': oster(b0, r0, b1, r1, rmax, SYY, sxx, tx), 'delta_yaklasik': oster_yaklasik(b0, r0, b1, r1, rmax),
                   'delta_rmax': {ad: oster(b0, r0, b1, r1, rm, SYY, sxx, tx)
                                  for ad, rm in [('1.3', min(1, 1.3*r1)), ('1.5', min(1, 1.5*r1)), ('2', min(1, 2*r1)), ('rmax_1', 1.0)]}}
    print('oster', hedef, v, E[hedef][v]['delta'], E[hedef][v]['delta_yaklasik'], flush=True)
# R2 artisinin kaynagi: kontrol degiskenleri olmadan yalnizca ana kurgunun sabit etkileriyle kurulan modelin R2 degeri ve yol katsayilari
k_s, r_s = olc(f'telafi ~ aracili + kurumlar | {FE}')
E['oster_sabit'] = {'r2_yalniz_sabit': r_s, 'b_yalniz_sabit': {v: k_s[v] for v in ('aracili', 'kurumlar')}, 'r2_kisitli_M1': O1[0][1], 'r2_tam_M1': O1[1][1],
                    'sabit_pay': (r_s - O1[0][1])/(O1[1][1] - O1[0][1])}
# hucre ici karsilastirma: sirket x urun-konu x ay
A['hucre'] = (A.sirket.astype(str)+'|'+A.urun_konu.astype(str)+'|'+A.ay.astype(str))
hh = A.groupby('hucre').yol.transform('nunique'); C = A[hh>1].copy(); C['hucre'] = C.hucre.astype('category')
E['hucre'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log + {KONT} | hucre + eyalet + hgun', C), G); E['hucre']['_hucre_n'] = int(C.hucre.nunique())
R['icsellik'] = E
del S, C, hh; A.drop(columns=['hucre'], inplace=True); gc.collect(); kaydet()
print('icsellik', time.time()-t0, flush=True)
# ---------------- Saglamlik (Tablo 5, Panel B)
SG = {}
F2 = f'telafi ~ aracili + kurumlar + gec_log + {KONT}'
SG['R1_sirket_FE'] = tid(fe(f'{F2} | {FE_S}', A), G)
SG['R1_sirket_FE_M1'] = tid(fe(f'telafi ~ aracili + kurumlar + {KONT} | {FE_S}', A), G)
SG['R2_iki_yonlu_kume'] = tid(fe(f'{F2} | {FE}', A, {'CRV1':'sirket+ay'}), G)
# R2b: sirket + alinma gunu iki yonlu kumeleme (ayni gun alinan sikayetlerin ortak sokuna karsi). M3 karsiligi modeller['M3b_iki_yonlu_gun'].
GUN = {'CRV1': 'sirket+dr_kod'}
SG['R2b_iki_yonlu_gun'] = {'M1': tid(fe(f'telafi ~ aracili + kurumlar + {KONT} | {FE}', A, GUN), G), 'M2': tid(fe(f'{F2} | {FE}', A, GUN), G),
                           'M2k': tid(fe(f'telafi ~ aracili + kurumlar + g1 + g2_3 + g4_7 + g8p + {KONT} | {FE}', A, GUN), G)}
buyuk5 = A.sirket.value_counts().index[:5]
SG['R3_ilk5_sirket_haric'] = tid(fe(f'{F2} | {FE}', A[~A.sirket.isin(buyuk5)]), G)
SG['R3_ilk5_adlar'] = [str(x) for x in buyuk5]
for ad, (b, s) in {'R4_2017_2020': ('2017-04-24','2020-12-31'), 'R4_2021_2024': ('2021-01-01','2024-12-31'), 'R4_2025_2026': ('2025-01-01','2026-06-30')}.items():
    d = A[(A.dr>=pd.Timestamp(b)) & (A.dr<=pd.Timestamp(s))]
    SG[ad] = tid(fe(f'{F2} | {FE}', d), G); SG[ad]['_n_ham'] = int(len(d))
SG['R5_gecikme_ust1_haric'] = tid(fe(f'{F2} | {FE}', A[A.gecikme<=A.gecikme.quantile(.99)]), G)
# R9: aracili yolun alt kanallari (karsilastirma dogrudan yol)
SG['R9_alt_kanal'] = tid(fe(f'telafi ~ telefon + posta + faks + eposta + kurumlar + gec_log + {KONT} | {FE}', A), ['telefon','posta','faks','eposta','kurumlar','gec_log'])
# R10: eyalet yerine posta kodunun ilk uc hanesi
SG['R10_posta_kodu'] = tid(fe(f'{F2} | sirket_yil + urun_konu + zip3 + ay + hgun', A), G); SG['R10_posta_kodu']['_zip3_n'] = int(A.zip3.nunique())
# R11: urun-konu yerine alt urun x alt konu
SG['R11_alt_urun_konu'] = tid(fe(f'{F2} | sirket_yil + alt_uk + eyalet + ay + hgun', A), G); SG['R11_alt_urun_konu']['_hucre'] = int(A.alt_uk.nunique())
# R12: etiket kontrolleri olmadan
SG['R12_etiketsiz'] = tid(fe(f'telafi ~ aracili + kurumlar + gec_log | {FE}', A), G)
R['saglamlik'] = SG
kaydet(); print('06 bitti', time.time()-t0, flush=True)
