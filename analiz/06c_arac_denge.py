# -*- coding: utf-8 -*-
"""Arac degiskenlerin (federal tatil yakinligi ve kurum kuyrugu) denge ve plasebo sinamalari.
(1) Denge: arac orneklemde (aracili ve kurumlar arasi yol, birlesik ve kanal ici) aracin gozlenen vaka ozelliklerini
    (yasli ve asker etiketi, kurumlar arasi yol payi, kart ve konut kredisi urun paylari) ana modelle ayni sabit etkiler altinda
    ongorup ongormedigi.
(2) Plasebo: vakanin formla girildigi dogrudan yolda tatil yakinliginin gecikme ve telafiyle bagi (model N raporlanir).
Girdi ve cikti: cikti/sonuclar.json (icsellik altina 'denge', 'denge_kanal_ici', 'denge_kuyruk' ve plasebo alanlari eklenir)."""
import json, warnings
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
json.dump(temiz(R), open(KOK/'cikti'/'sonuclar.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: R['icsellik'][k] for k in ('denge', 'denge_kanal_ici', 'denge_kuyruk', 'plasebo_dogrudan', 'plasebo_gecikme_dogrudan')}, ensure_ascii=False, indent=1))
