# -*- coding: utf-8 -*-
"""Arac degiskenin (federal tatil yakinligi) denge ve plasebo sinamalari.
(1) Denge: arac orneklemde (aracili ve kurumlar arasi yol) tatil yakinliginin gozlenen vaka ozelliklerini
    (yasli ve asker etiketi, kurumlar arasi yol payi, kart ve konut kredisi urun paylari)
    ana modelle ayni sabit etkiler altinda ongorup ongormedigi.
(2) Plasebo: vakanin otomatik formla girildigi dogrudan yolda tatil yakinliginin telafiyle indirgenmis bagi.
Girdi ve cikti: cikti/sonuclar.json (icsellik altina 'denge' ve 'plasebo_dogrudan' eklenir)."""
import json, warnings
warnings.filterwarnings('ignore')
from ortak import KOK, oku, hazirla, FE, KONT, tid, fe
R = json.load(open(KOK/'cikti'/'sonuclar.json'))
A = hazirla(oku("urun_ailesi<>'Kredi raporlama' and yanit not in ('In progress','Untimely response','')"))
S = A[A.yol != 'Doğrudan'].copy()
S['kredi_karti'] = (S.urun_ailesi.astype(str) == 'Kredi ve ön ödemeli kart').astype('int8')
S['ipotek'] = (S.urun_ailesi.astype(str) == 'Konut kredisi').astype('int8')
FE_D = FE.replace('urun_konu + ', '')  # urun paylari sinanirken urun sabiti cikarilir
D = {}
for v, f in [('yasli', FE), ('asker', FE), ('kurumlar', FE), ('kredi_karti', FE_D), ('ipotek', FE_D)]:
    D[v] = tid(fe(f'{v} ~ tatil_yakin | {f}', S), ['tatil_yakin'])['tatil_yakin']
    D[v]['ort'] = float(S[v].mean())
R['icsellik']['denge'] = D
P = A[A.yol == 'Doğrudan']
R['icsellik']['plasebo_dogrudan'] = dict(tid(fe(f'telafi ~ tatil_yakin + {KONT} | {FE}', P), ['tatil_yakin'])['tatil_yakin'], n=int(len(P)))
R['icsellik']['plasebo_gecikme_dogrudan'] = tid(fe(f'gec_log ~ tatil_yakin + {KONT} | {FE}', P), ['tatil_yakin'])['tatil_yakin']
json.dump(R, open(KOK/'cikti'/'sonuclar.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: R['icsellik'][k] for k in ('denge', 'plasebo_dogrudan', 'plasebo_gecikme_dogrudan')}, ensure_ascii=False, indent=1))
