# -*- coding: utf-8 -*-
"""Crossref literatur taramasi. Her sorgu icin alaka sirasina gore ilk 100 dergi makalesi indirilir.
Ham kayitlar literatur/ham/ altina JSONL, sorgu ozeti literatur/sorgular.csv dosyasina yazilir."""
import json, time, csv, pathlib, requests, datetime as dt
KOK = pathlib.Path(__file__).resolve().parent.parent
HAM = KOK/'literatur'/'ham'; HAM.mkdir(parents=True, exist_ok=True)
BAS, SON, UST = '2000-01-01', '2026-11-26', 100
SORGULAR = [
 ('S01','devir','chatbot human agent handoff customer service'),
 ('S02','devir','chatbot escalation human agent service failure'),
 ('S03','devir','human-chatbot collaboration customer service transfer'),
 ('S04','devir','handoff information loss coordination organization'),
 ('S05','devir','organizational information processing design uncertainty'),
 ('S06','yetki','frontline employee empowerment service recovery'),
 ('S07','yetki','decision authority delegation customer complaint resolution'),
 ('S08','telafi','service recovery complaint handling justice'),
 ('S09','telafi','complaint handling meta-analysis customer satisfaction'),
 ('S10','telafi','service recovery speed waiting time response'),
 ('S11','kurum','Consumer Financial Protection Bureau consumer complaints'),
 ('S12','kurum','consumer complaint database financial institutions'),
 ('S13','kurum','regulator complaint channel firm response'),
 ('S14','kanal','omnichannel customer service channel choice complaint'),
 ('S15','tr','şikayet yönetimi müşteri memnuniyeti dijital'),
 ('S16','tr','sohbet robotu müşteri hizmetleri'),
 ('S17','tr','çevrimiçi şikâyet tüketici işletme yanıtı'),
]
S = requests.Session(); S.headers['User-Agent'] = 'literature-search/1.0 (python-requests)'
def indir(q):
    kay, imlec, top = [], '*', None
    while len(kay) < UST:
        p = {'query.bibliographic': q, 'filter': f'type:journal-article,from-pub-date:{BAS},until-pub-date:{SON}',
             'rows': 100, 'cursor': imlec, 'sort': 'score', 'order': 'desc',
             'select': 'DOI,title,container-title,published,author,abstract,type,is-referenced-by-count,issued'}
        r = None
        for k in range(6):
            try:
                r = S.get('https://api.crossref.org/works', params=p, timeout=90)
                if r.status_code == 200: break
            except requests.RequestException: pass
            time.sleep(2**k)
        if r is None or r.status_code != 200: raise RuntimeError(f'Crossref yanit vermedi: {q}')
        m = r.json()['message']; top = m['total-results']
        if not m['items']: break
        kay += m['items']; imlec = m['next-cursor']; time.sleep(0.5)
    return top, kay[:UST]
with open(KOK/'literatur'/'sorgular.csv','w',newline='',encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['sorgu_no','tema','sorgu','crossref_isabet','indirilen','tarih'])
    for no, tema, q in SORGULAR:
        top, kay = indir(q)
        with open(HAM/f'{no}.jsonl','w',encoding='utf-8') as g:
            for x in kay: g.write(json.dumps(x, ensure_ascii=False)+'\n')
        w.writerow([no, tema, q, top, len(kay), dt.date.today().isoformat()]); print(no, top, len(kay), flush=True)
