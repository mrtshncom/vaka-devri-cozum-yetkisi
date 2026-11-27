# -*- coding: utf-8 -*-
"""Aday kaynaklarin Crossref kaydi (dogrulama) ve ozet metni (Crossref, yoksa OpenAlex) indirilir."""
import requests, json, time, pathlib, re, sys
KOK = pathlib.Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers['User-Agent']='literature-search/1.0'
LISTE = [KOK/'literatur'/'aday_doi.txt', KOK/'literatur'/'ek_doi.txt']  # ek_doi: sonradan eklenen yontem kaynaklari ve hedefli eklemeler
if '--ek' in sys.argv: LISTE = LISTE[1:]   # yalnizca sonradan eklenen kaynaklar
DOI = [l.split('#')[0].strip() for f in LISTE if f.exists() for l in open(f) if l.split('#')[0].strip()]
def get(u, p=None):
    for k in range(6):
        try:
            r = S.get(u, params=p, timeout=60)
            if r.status_code == 200: return r.json()
            if r.status_code == 404: return None
        except Exception: pass
        time.sleep(3*(k+1))
for d in DOI:
    f = KOK/'literatur'/'crossref'/(d.replace('/','_')+'.json')
    if not f.exists():
        j = get('https://api.crossref.org/works/'+d)
        if j is None: print('CROSSREF YOK', d); continue
        json.dump(j, open(f,'w'), ensure_ascii=False)
    m = json.load(open(f))['message']
    ab = re.sub(r'<[^>]+>',' ', m.get('abstract','') or '').strip(); kay='crossref'
    if not ab:
        o = get('https://api.openalex.org/works/doi:'+d)
        if o and o.get('abstract_inverted_index'):
            ab = ' '.join(k for k,_ in sorted(((k,p) for k,ps in o['abstract_inverted_index'].items() for p in ps), key=lambda t:t[1])); kay='openalex'
        else: kay='yok'
    open(KOK/'literatur'/'ozet'/(d.replace('/','_')+'.txt'),'w').write(f'[{kay}] '+ab)
    au = '; '.join(f"{a.get('family','')}, {a.get('given','')}" for a in m.get('author',[]))
    print(d,'|',m.get('issued',{}).get('date-parts'),'|',au[:80],'|',(m.get('title') or [''])[0][:70],'|',(m.get('container-title') or [''])[0][:40],'|',m.get('volume'),m.get('issue'),m.get('page') or m.get('article-number'),'|',kay,len(ab),'| upd:',[u.get('type') for u in m.get('updated-by',[])] if m.get('updated-by') else '')
    time.sleep(0.4)
