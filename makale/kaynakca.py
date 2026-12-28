# -*- coding: utf-8 -*-
"""Crossref kayitlarindan APA 7 kaynakca ve metin ici atif ureticisi.
Her alan (yazar, yil, baslik, dergi, cilt, sayi, sayfa, DOI) dogrudan Crossref JSON kaydindan alinir.
Crossref kaydinin eksik biraktigi ya da yayinin PDF'inde basili bicimden ayrildigi alanlar icin belgelenmis duzeltme tablolari
(BASLIK_DUZELTME, AD_DUZELTME, SAYFA_DUZELTME, YIL_DUZELTME, DERGI_DUZELTME) kullanilir."""
import json, html, re, pathlib
KOK = pathlib.Path(__file__).resolve().parent.parent
CR = KOK/'literatur'/'crossref'

ANAHTAR = {
 'galbraith': '10.1287/inte.4.3.28', 'tushman': '10.2307/257550', 'dobrajska': '10.1287/orsc.2014.0954',
 'lebaron': '10.1287/orsc.2015.1043', 'leyer': '10.1108/bpmj-01-2019-0041', 'tax': '10.1177/002224299806200205',
 'smith': '10.1177/002224379903600305', 'homburg': '10.1509/jmkg.69.3.95.66367', 'gelbrich': '10.1177/1094670510387914',
 'taylor': '10.1177/002224299405800205', 'boshoff': '10.1108/09564230010310295', 'hewagama': '10.1016/j.ijhm.2019.03.006',
 'chacon': '10.1002/cb.70185', 'zhang': '10.1057/s41599-026-08477-1', 'ozuem': '10.1002/mar.22051',
 'begley': '10.1016/j.jfineco.2021.03.001', 'hayes': '10.1111/1475-679x.12364', 'dou': '10.1017/s0022109023000613',
 'cui': '10.3389/frbhe.2026.1981505', 'haendler': '10.2139/ssrn.3766485', 'tuncez': '10.29029/busbed.1583605',
 'kutlu': '10.33712/mana.1760736', 'akgumus': '10.54525/tbbmd.1163852', 'oster': '10.1080/07350015.2016.1227711',
 'staiger': '10.2307/2171753', 'correia': '10.1177/1536867x20909691', 'horrace': '10.1016/j.econlet.2005.08.024',
 'greene': '10.1111/j.1368-423x.2004.00123.x', 'cameron': '10.1198/jbes.2010.07136', 'abadie': '10.1093/qje/qjac038',
 'bh': '10.1111/j.2517-6161.1995.tb02031.x', 'duckdb': '10.1145/3299869.3320212', 'pandas': '10.25080/Majora-92bf1922-00a',
 'statsmodels': '10.25080/Majora-92bf1922-011', 'numpy': '10.1038/s41586-020-2649-2', 'scipy': '10.1038/s41592-019-0686-2',
 'mpl': '10.1109/MCSE.2007.55',
 # istege bagli kaynaklar (metinde kullanilirsa kaynakcaya girer)
 'ngam': '10.1108/msq-03-2013-0033', 'adam': '10.1007/s12525-020-00414-7', 'agni': '10.1016/j.ijinfomgt.2023.102679',
 'kocabas': '10.18094/josc.976876', 'lee': '10.1111/j.1470-6431.2010.00992.x', 'frasquet': '10.1016/j.jretconser.2018.11.007',
 'gimpel': '10.1177/1532673x20962414', 'estelami': '10.1108/jfc-03-2023-0070', 'birkenmaier': '10.61190/fsr.v33i2.4057',
 'arora': '10.1136/qshc.2006.018952',
 'shin': '10.1038/s41562-026-02409-4', 'sepehri': '10.1016/j.ijresmar.2026.04.004', 'sun': '10.1093/pnasnexus/pgag086',
 'ozalp': '10.54722/iletisimvediplomasi.1666175', 'bahadir': '10.21492/inuhfd.649124',
 'ayres': '10.2139/ssrn.2295157', 'gaure': '10.1016/j.csda.2013.03.024', 'imai': '10.1037/a0020761', 'olea': '10.1080/00401706.2013.806694',
}
# Crossref'te bilesik soyadi bolunmus kayitlar: (family, given) -> (APA soyadi, ad). Kaynak dogrulama raporunda belirtilir.
# Crossref'te tumu buyuk harfle kayitli ve yalniz ozel addan olusan basliklar
BASLIK_DUZELTME = {'10.21492/inuhfd.649124': 'Türkiye Bankalar Birliği Bireysel Müşteri Hakem Heyeti',
                   '10.54525/tbbmd.1163852': 'Bankacılık sektörü için topluluk öğrenimini kullanan iki aşamalı bir müşteri şikâyet yönetimi'}
AD_DUZELTME = {('Olea', 'José Luis Montiel'): ('Montiel Olea', 'José Luis')}
# Crossref kaydi yalniz baslangic sayfasini verdiginde sayfa araligi ikinci bir kayittan tamamlanir.
# Tushman ve Nadler (1978): Crossref 10.2307/257550 kaydinda sayfa '613'; Semantic Scholar kaydinda
# (DOI 10.5465/amr.1978.4305791, Academy of Management Review, cilt 3) sayfalar 613-624.
SAYFA_DUZELTME = {'10.2307/257550': '613-624'}
# Yayinin PDF'inde basili yil ve dergi adi. Abadie vd.: 'Vol. 138 2023 Issue 1' (Crossref basim tarihi 15 Aralik 2022).
YIL_DUZELTME = {'10.1093/qje/qjac038': '2023'}
DERGI_DUZELTME = {'10.1177/1536867x20909691': 'The Stata Journal', '10.18094/josc.976876': 'Selçuk İletişim Dergisi'}
CFPB = {
 'tr': {'yazar': 'Consumer Financial Protection Bureau', 'kisa': 'CFPB', 'yil': '2026',
        'kunye': 'Consumer Financial Protection Bureau. (2026). <i>Consumer complaint database</i> [Veri seti]. 26 Kasım 2026 tarihinde https://www.consumerfinance.gov/data-research/consumer-complaints/ adresinden erişildi.'},
 'en': {'yazar': 'Consumer Financial Protection Bureau', 'kisa': 'CFPB', 'yil': '2026',
        'kunye': 'Consumer Financial Protection Bureau. (2026). <i>Consumer complaint database</i> [Data set]. Retrieved November 26, 2026, from https://www.consumerfinance.gov/data-research/consumer-complaints/'},
}

def kayit(doi):
    f = CR/(doi.replace('/', '_')+'.json')
    m = json.load(open(f)); return m.get('message', m)

def temiz(s):
    s = html.unescape(s or ''); s = re.sub(r'<[^>]+>', '', s); return re.sub(r'\s+', ' ', s).strip()

def tr_kucuk(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()

OZEL_AD = ['Consumer Financial Protection Bureau', 'Türkiye Bankalar Birliği Bireysel Müşteri Hakem Heyeti', 'United States', 'Americans',
           'CİMER', 'Python', 'Covid-19', 'American', 'Fortune', 'Poisson']
def cumle_duzeni(t):
    """APA 7 cumle duzeni: ilk sozcuk, iki nokta ve soru isaretinden sonraki ilk sozcuk, kisaltmalar (CFPB, HRM, OLS),
    ic buyuk harf tasiyan adlar (DuckDB, NumPy) ve ozel adlar buyuk kalir, diger sozcukler kucuk harfe cevrilir."""
    if t.upper() == t:  # tumu buyuk harfle kayitli baslik
        tr = any(c in t for c in 'çğıöşüÇĞİÖŞÜâÂ'); kk = tr_kucuk if tr else str.lower
        k = kk(t); return ('İ' + k[1:]) if k.startswith('i') and tr else k[:1].upper() + k[1:]
    korunan = {}
    for i, a in enumerate(OZEL_AD):
        if a in t: t = t.replace(a, f'§{i}§'); korunan[f'§{i}§'] = a
    tr = any(c in t for c in 'çğıöşüÇĞİÖŞÜâÂ')  # ozel adlar ayrildiktan sonra dil belirlenir
    kk = tr_kucuk if tr else str.lower
    out = []; bas = True
    for w in t.split(' '):
        if '§' in w: out.append(w); bas = False; continue
        parca = []
        for j, q in enumerate(w.split('-')):
            harf = [c for c in q if c.isalpha()]
            ic_buyuk = any(c.isupper() for c in harf[1:]) or (any(c.isdigit() for c in q) and any(c.isupper() for c in harf))
            if bas and j == 0 and harf and '.' not in q.strip('“”"’.'):
                i0 = next(i for i, c in enumerate(q) if c.isalpha()); parca.append(q[:i0] + q[i0].upper() + q[i0+1:])
            elif (bas and j == 0) or ic_buyuk or not harf: parca.append(q)
            else:
                i0 = next(i for i, c in enumerate(q) if c.isalpha())
                parca.append(q[:i0] + kk(q[i0]) + q[i0+1:])
        out.append('-'.join(parca)); bas = w.endswith((':', '?', '!'))
    s = ' '.join(out)
    for k, a in korunan.items(): s = s.replace(k, a)
    return s

def bas_harf(ad):
    parca = []
    for p in ad.replace('.', ' ').split():
        if '-' in p: parca.append('-'.join(x[0] + '.' for x in p.split('-') if x))
        else: parca.append(p[0] + '.')
    return ' '.join(parca)

def ad_duzelt(s, tr=False):
    """Crossref'te tumu buyuk harfle kayitli soyadlari APA bicimine getirir (HAYES -> Hayes)."""
    if s.upper() != s or len(s) < 2: return s
    kk = tr_kucuk if tr else str.lower
    return ' '.join(w[:1] + kk(w[1:]) for w in s.split())

def yazarlar(m):
    out = []; tum = ' '.join(a.get('family', '') + a.get('given', '') for a in m.get('author', []))
    tr = any(c in tum for c in 'İŞĞÜÖÇ')
    for a in m.get('author', []):
        if (a.get('family'), a.get('given')) in AD_DUZELTME:
            f, g = AD_DUZELTME[(a['family'], a['given'])]; out.append((f, bas_harf(g)))
        elif 'family' in a: out.append((ad_duzelt(a['family'], tr), bas_harf(a.get('given', ''))))
        else: out.append((a.get('name', ''), ''))
    return out

def yil(m):
    if m.get('DOI', '').lower() in YIL_DUZELTME: return YIL_DUZELTME[m['DOI'].lower()]
    for k in ('published-print', 'issued', 'published-online'):
        if m.get(k, {}).get('date-parts') and m[k]['date-parts'][0][0]: return str(m[k]['date-parts'][0][0])

def yazar_listesi(y):
    f = [f'{s}, {i}' if i else s for s, i in y]
    if len(f) == 1: return f[0]
    if len(f) <= 20: return ', '.join(f[:-1]) + ', & ' + f[-1]
    return ', '.join(f[:19]) + ', . . . ' + f[-1]

def kunye(anahtar, dil='tr'):
    if anahtar == 'cfpb': return CFPB[dil]['kunye']
    doi = ANAHTAR[anahtar]; m = kayit(doi)
    y = yazar_listesi(yazarlar(m)); yl = yil(m)
    t = BASLIK_DUZELTME.get(doi) or cumle_duzeni(temiz(m['title'][0]))
    tur = m.get('type'); kap = [temiz(x) for x in m.get('container-title', [])]
    doi_url = 'https://doi.org/' + m['DOI']
    son = '' if t[-1:] in '?.!' else '.'
    if tur == 'journal-article':
        d = DERGI_DUZELTME.get(doi) or (kap[0] if kap else '')
        s = f'{y} ({yl}). {t}{son} <i>{d}</i>'
        if m.get('volume'):
            s += f', <i>{m["volume"]}</i>'
            if m.get('issue'): s += f'({m["issue"]})'
        elif m.get('issue'): s += f', ({m["issue"]})'
        sayfa = SAYFA_DUZELTME.get(doi) or m.get('page')
        if sayfa and '-' in sayfa: s += ', ' + sayfa.replace('-', '–')
        elif m.get('article-number'): s += ', ' + m['article-number']
        elif sayfa: s += ', ' + sayfa
        return s + '. ' + doi_url
    if tur == 'proceedings-article':
        d = kap[-1] if kap else ''
        sf = m.get('page', '').replace('-', '–')
        if dil == 'tr': s = f'{y} ({yl}). {t}{son} <i>{d}</i> içinde (s. {sf}). {temiz(m.get("publisher"))}.'
        else: s = f'{y} ({yl}). {t}{son} In <i>{d}</i> (pp. {sf}). {temiz(m.get("publisher"))}.'
        return s + ' ' + doi_url
    if tur == 'posted-content':
        etiket = '[Ön baskı]' if dil == 'tr' else '[Preprint]'
        return f'{y} ({yl}). <i>{t}</i> {etiket}. {m.get("group-title") or "SSRN"}. ' + doi_url
    raise ValueError(tur)

def atif(anahtar, dil='tr', anlati=False):
    """Parantez ici: (Galbraith, 1974), (Tushman & Nadler, 1978), (Tax vd., 1998). Anlati: Tax vd. (1998)."""
    if anahtar == 'cfpb':
        return f'{CFPB[dil]["kisa"]} ({CFPB[dil]["yil"]})' if anlati else f'({CFPB[dil]["kisa"]}, {CFPB[dil]["yil"]})'
    m = kayit(ANAHTAR[anahtar]); y = [s for s, _ in yazarlar(m)]; yl = yil(m)
    vd = 'vd.' if dil == 'tr' else 'et al.'; ve = 've' if dil == 'tr' else 'and'
    if len(y) == 1: a = y[0]; an = y[0]
    elif len(y) == 2: a = f'{y[0]} & {y[1]}'; an = f'{y[0]} {ve} {y[1]}'
    else: a = f'{y[0]} {vd}'; an = a
    return f'{an} ({yl})' if anlati else f'({a}, {yl})'

def sirala_anahtari(anahtar):
    if anahtar == 'cfpb': return ('consumer financial protection bureau', '2026')
    m = kayit(ANAHTAR[anahtar]); y = yazarlar(m)
    return (tr_kucuk(' '.join(s for s, _ in y)), yil(m))

if __name__ == '__main__':
    for k in list(ANAHTAR)[:37] + ['cfpb']:
        print(atif(k), '|', kunye(k))
