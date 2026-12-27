# -*- coding: utf-8 -*-
"""Arac degiskenlerin (federal tatil yakinligi ve kurum kuyrugu) denge ve plasebo sinamalari.
(1) Denge: arac orneklemde (aracili ve kurumlar arasi yol, birlesik ve kanal ici) aracin gozlenen vaka ozelliklerini
    (yasli ve asker etiketi, kurumlar arasi yol payi, kart ve konut kredisi urun paylari) ana modelle ayni sabit etkiler altinda
    ongorup ongormedigi.
(2) Plasebo: vakanin formla girildigi dogrudan yolda tatil yakinliginin gecikme ve telafiyle bagi (model N raporlanir).
(3) Aracin kaydirdigi gecikme araligi: arac orneklemde tatil yakinliginin gecikmenin en az 1, 2, 4 ve 8 gun olma olasiligiyla bagi.
(4) Kuyruk aracinin kapsami: kuyruk, alinma gunu CFPB'ye butun urunlerde (kredi raporlama dahil) gelen ve odak sirkete ait olmayan
    sikayet sayisinin logaritmasidir. Karsilastirma icin ilk asama tatil yakinligi denetimiyle ve kredi raporlama disindaki gunluk
    sayimla yeniden tahmin edilir.
Girdi ve cikti: cikti/sonuclar.json (icsellik altina 'denge', 'denge_kanal_ici', 'denge_kuyruk', plasebo, 'arac_aralik' ve
'kuyruk_kapsam' alanlari eklenir)."""
import json, warnings, numpy as np, duckdb
warnings.filterwarnings('ignore')
from ortak import KOK, ANA, oku, hazirla, FE, KONT, tid, fe, temiz
R = json.load(open(KOK/'cikti'/'sonuclar.json'))
A = hazirla(oku(ANA))
S = A[A.yol != 'Doğrudan'].copy()
S['kredi_karti'] = (S.urun_ailesi.astype(str) == 'Kredi ve ön ödemeli kart').astype('int8')
S['ipotek'] = (S.urun_ailesi.astype(str) == 'Konut kredisi').astype('int8')
FE_D = FE.replace('urun_konu + ', '')  # urun paylari sinanirken urun sabiti cikarilir
def denge(d, z, degiskenler):
    o = {}
    for v in degiskenler:
        f = FE_D if v in ('kredi_karti', 'ipotek') else FE
        o[v] = tid(fe(f'{v} ~ {z} | {f}', d), [z])[z]; o[v]['ort'] = float(d[v].mean())
    return o
D = ['yasli', 'asker', 'kurumlar', 'kredi_karti', 'ipotek']
R['icsellik']['denge'] = denge(S, 'tatil_yakin', D)
R['icsellik']['denge_kanal_ici'] = {'Aracılı': denge(S[S.yol == 'Aracılı'], 'tatil_yakin', [v for v in D if v != 'kurumlar']),
                                    'Kurumlar arası': denge(S[S.yol == 'Kurumlar arası'], 'tatil_yakin', [v for v in D if v != 'kurumlar'])}
R['icsellik']['denge_kuyruk'] = denge(S, 'kuyruk', D)
P = A[A.yol == 'Doğrudan']
m = fe(f'telafi ~ tatil_yakin + {KONT} | {FE}', P)
R['icsellik']['plasebo_dogrudan'] = dict(tid(m, ['tatil_yakin'])['tatil_yakin'], n=int(m._N), n_ham=int(len(P)))
m = fe(f'gec_log ~ tatil_yakin + {KONT} | {FE}', P)
R['icsellik']['plasebo_gecikme_dogrudan'] = dict(tid(m, ['tatil_yakin'])['tatil_yakin'], n=int(m._N), F=float(m.tidy().loc['tatil_yakin', 't value']**2))
# (3) tatil yakinliginin kaydirdigi gecikme araligi
AR = {'tatil_pay': float(S.tatil_yakin.mean())}
for k in (1, 2, 4, 8):
    S['esik'] = (S.gecikme >= k).astype('int8')
    AR[f'en_az_{k}_gun'] = dict(tid(fe(f'esik ~ tatil_yakin + kurumlar + {KONT} | {FE}', S), ['tatil_yakin'])['tatil_yakin'], ort=float(S.esik.mean()))
R['icsellik']['arac_aralik'] = AR
# (4) kuyruk aracinin kapsami ve tatil denetimi
PQ = str(KOK/'veri'/'analiz.parquet')
gun = duckdb.sql(f"select dr, count(*) n_gun_kd from '{PQ}' where urun_ailesi<>'Kredi raporlama' group by 1").df()
fg = duckdb.sql(f"select dr, sirket, count(*) n_fg_kd from '{PQ}' where urun_ailesi<>'Kredi raporlama' group by 1, 2").df()
S['sirket_s'] = S.sirket.astype(str); fg['sirket_s'] = fg.sirket.astype(str)
S = S.merge(gun, on='dr', how='left').merge(fg[['dr', 'sirket_s', 'n_fg_kd']], on=['dr', 'sirket_s'], how='left')
S['kuyruk_kd'] = np.log((S.n_gun_kd - S.n_fg_kd.fillna(0)).clip(lower=1))
def ilk_asama(z, ek=''):
    f = f'gec_log ~ {z}{ek} + kurumlar + {KONT} | {FE}'
    m1 = fe(f, S); m2 = fe(f, S, {'CRV1': 'sirket+dr_kod'})
    o = tid(m1, [z, 'tatil_yakin']); o['F_kume'] = float(m1.tidy().loc[z, 't value']**2); o['F_iki_yonlu'] = float(m2.tidy().loc[z, 't value']**2)
    return o
R['icsellik']['kuyruk_kapsam'] = {'tum_urunler': ilk_asama('kuyruk'), 'tum_urunler_tatil_denetimli': ilk_asama('kuyruk', ' + tatil_yakin'),
                                  'kredi_raporlama_disi': ilk_asama('kuyruk_kd'), 'kredi_raporlama_disi_tatil_denetimli': ilk_asama('kuyruk_kd', ' + tatil_yakin'),
                                  'korelasyon': float(np.corrcoef(S.kuyruk, S.kuyruk_kd)[0, 1]), 'gunluk_ort_tum': float(S.n_gun.mean()),
                                  'gunluk_ort_kredi_raporlama_disi': float(S.n_gun_kd.mean())}
json.dump(temiz(R), open(KOK/'cikti'/'sonuclar.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: R['icsellik'][k] for k in ('denge', 'denge_kanal_ici', 'denge_kuyruk', 'plasebo_dogrudan', 'plasebo_gecikme_dogrudan', 'arac_aralik', 'kuyruk_kapsam')}, ensure_ascii=False, indent=1))
