# -*- coding: utf-8 -*-
"""OpenAlex yalnizca bulma araci olarak kullanilir. Dogrulama Crossref uzerinden yapilir."""
import requests, json, time, pathlib, sys
KOK = pathlib.Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers['User-Agent']='literature-search/1.0'
Q = [('O01','"Consumer Financial Protection Bureau" complaints'),('O02','CFPB complaint database'),('O03','chatbot handoff human agent'),
     ('O04','escalation to human agent chatbot'),('O05','human-AI handover customer service'),('O06','service recovery response time complaint'),
     ('O07','complaint handling employee empowerment authority'),('O08','handoff information loss service'),('O09','consumer complaints regulator firm response'),
     ('O10','chatbot failure human intervention customer')]
out={}
for no,q in Q:
    r=S.get('https://api.openalex.org/works',params={'search':q,'filter':'type:article,from_publication_date:2000-01-01','per-page':50,'sort':'relevance_score:desc'},timeout=60).json()
    out[no]={'q':q,'n':r['meta']['count'],'items':[{'doi':(w.get('doi') or '').replace('https://doi.org/',''),'title':w.get('title'),'year':w.get('publication_year'),
        'venue':((w.get('primary_location') or {}).get('source') or {}).get('display_name'),'cites':w.get('cited_by_count'),
        'abstract':' '.join(k for k,_ in sorted(((k,p) for k,ps in (w.get('abstract_inverted_index') or {}).items() for p in ps), key=lambda t:t[1]))} for w in r['results']]}
    time.sleep(0.5)
json.dump(out,open(KOK/'literatur'/'openalex_bulma.json','w'),ensure_ascii=False,indent=0)
for no,v in out.items():
    print('=====',no,v['q'],v['n'])
    for w in v['items'][:20]: print(w['cites'],w['year'],w['doi'],(w['title'] or '')[:100],'|',(w['venue'] or '')[:35],'|A' if w['abstract'] else '|-')
