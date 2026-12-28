# -*- coding: utf-8 -*-
"""Icerik kaynaklari icin doldurulmus veri cikarma formu (literatur/veri_cikarma_formu.csv).
Kunye ve yayin turu Crossref kaydindan, tema, desen, ana sonuc, nitelik ve modelle baglanti Tablo 1 kaynagindan
ve ozetten ve tam metinden alinti analiz/sentez.py dosyasindan (LIT, KANIT, TAM_METIN) alinir. Orneklem, degiskenler ve
tema atama gerekcesi ozet okunarak doldurulmus, ana sonuc ve tema tam metinle karsilastirilmistir."""
import csv, sys, pathlib
KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK/'makale'))
sys.path.insert(0, str(KOK/'analiz'))
import kaynakca as K

from sentez import EL, LIT, KANIT, TAM_METIN, alinti

if __name__ == '__main__':
    satir = []
    for k, tema, desen, sonuc, nit, bag in LIT:
        m = K.kayit(K.ANAHTAR[k]); o, bd, bg, gr = EL[k]
        satir.append({'anahtar': k, 'doi': K.ANAHTAR[k], 'kunye': K.temiz(K.kunye(k, 'tr')), 'yayin_turu': m.get('type'),
                      'arastirma_deseni_ve_veri': desen, 'orneklem': o, 'bagimsiz_degiskenler': bd, 'bagimli_degiskenler': bg,
                      'ana_sonuc': sonuc, 'ozetten_alinti': ' | '.join(dict.fromkeys(KANIT[k].values())) if isinstance(KANIT.get(k), dict) else KANIT.get(k, ''), 'tam_metin_alintisi': TAM_METIN[k][0], 'tam_metin_sayfasi': TAM_METIN[k][1], 'temalar': tema, 'tema_atama_gerekcesi': gr,
                      'nitelik_duzeyi': nit, 'modelle_baglanti': bag})
    yol = KOK/'literatur'/'veri_cikarma_formu.csv'
    with open(yol, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(satir[0])); w.writeheader(); w.writerows(satir)
    print(yol, len(satir))
