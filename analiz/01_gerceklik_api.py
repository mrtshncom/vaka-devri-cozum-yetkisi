# -*- coding: utf-8 -*-
"""Veri setinin CFPB resmi API kaydiyla karsilastirilmasi.
(1) Toplam kayit sayisi, (2) aylik kayit sayilari, (3) rastgele 2.000 kaydin alan duzeyinde eslesmesi."""
import duckdb, json, time, random, requests, pathlib, sys, datetime as dt
KOK = pathlib.Path(__file__).resolve().parent.parent
PQ = KOK/'veri'/'complaints.parquet'; OUT = KOK/'cikti'
B = "https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/"
S = requests.Session(); S.headers['User-Agent'] = 'academic-replication-check'
con = duckdb.connect(); con.execute(f"create view c as select * from '{PQ}'")
def get(url, params=None):
    for k in range(8):
        try:
            r = S.get(url, params=params, timeout=(10, 30))
            if r.status_code == 200: return r.json()
            print('durum', r.status_code, url, file=sys.stderr, flush=True)
            if r.status_code == 429:  # hiz siniri: bekle ve yeniden dene
                time.sleep(float(r.headers.get('Retry-After') or 30) + 5*k); continue
        except Exception as e: print('hata', type(e).__name__, url, file=sys.stderr, flush=True)
        time.sleep(2*(k+1))
    return None
ARA = OUT/'api_ara'; ARA.mkdir(exist_ok=True)  # ara kayit: kesilen calisma kaldigi yerden surer
def log(*a): print(*a, flush=True)
sonuc = {'kontrol_zamani_utc': dt.datetime.now(dt.UTC).isoformat(timespec='seconds')}
meta = get(B, {'size':0,'no_aggs':'true'})
if meta is None: raise SystemExit('CFPB arayuzu yanit vermedi; betik yeniden calistirilabilir, onbellek kaldigi yerden surer')
sonuc['api_toplam'] = meta['_meta']['total_record_count']; sonuc['api_last_updated'] = meta['_meta']['last_updated']
sonuc['dosya_toplam'] = con.execute("select count(*) from c").fetchone()[0]
# aylik sayilar
aylar = con.execute("""select substr("Date received",1,7) ay, count(*) n from c group by 1 order by 1""").fetchall()
aylik = json.load(open(ARA/'aylik.json')) if (ARA/'aylik.json').exists() else []
for ay, n in aylar[len(aylik):]:
    y, m = map(int, ay.split('-')); bas = dt.date(y, m, 1)
    son = (dt.date(y+1,1,1) if m==12 else dt.date(y,m+1,1)) - dt.timedelta(days=1)
    j = get(B, {'size':0,'no_aggs':'true','date_received_min':bas.isoformat(),'date_received_max':son.isoformat()})
    aylik.append({'ay':ay,'dosya':n,'api':j['hits']['total']['value'] if j else None}); time.sleep(0.1)
json.dump(aylik, open(ARA/'aylik.json', 'w')); sonuc['aylik'] = aylik; log('aylik bitti', len(aylik))
# alan duzeyi orneklem
random.seed(20261126)
ids = [r[0] for r in con.execute('select "Complaint ID" from c').fetchall()]
orn = random.sample(ids, 2000); del ids
satir = {r[-1]: r for r in con.execute('select "Date received","Product","Sub-product","Issue","Sub-issue","Company public response","Company","State","ZIP code","Tags","Submitted via","Date sent to company","Company response to consumer","Timely response?","Complaint ID" from c where "Complaint ID" in (select unnest(?))', [orn]).fetchall()}
alan = [("Date received","date_received"),("Product","product"),("Sub-product","sub_product"),("Issue","issue"),("Sub-issue","sub_issue"),("Company public response","company_public_response"),("Company","company"),("State","state"),("ZIP code","zip_code"),("Tags","tags"),("Submitted via","submitted_via"),("Date sent to company","date_sent_to_company"),("Company response to consumer","company_response"),("Timely response?","timely")]
say = {a[0]:[0,0] for a in alan}; bulunamayan = 0; uyusmaz = []
KF = ARA/'kayitlar.jsonl'; onceki = {}
if KF.exists():
    for l in open(KF):
        d = json.loads(l)
        if d['j'] is not None: onceki[d['id']] = d['j']   # basarisiz istekler (None) onbellege alinmaz; yeniden denenir
with open(KF, 'a') as fk:
    for i, cid in enumerate(orn):
        if cid in onceki: continue
        j = get(B + str(cid)); time.sleep(0.4)
        if j is None: log('istek basarisiz, bu kayit sonraki calistirmada yeniden denenir', cid); continue
        onceki[cid] = j
        fk.write(json.dumps({'id': cid, 'j': j}) + '\n'); fk.flush()
        if i % 100 == 0: log('kayit', i)
yanit = [(cid, onceki.get(cid)) for cid in orn]
log('kayit sorgulari bitti', len(yanit))
basarisiz = 0
for cid, j in yanit:
    if j is None: basarisiz += 1; continue
    if j['hits']['total']['value'] == 0: bulunamayan += 1; continue
    s = j['hits']['hits'][0]['_source']; r = satir[cid]
    for k,(fa, aa) in enumerate(alan):
        v = s.get(aa); v = '' if v is None else str(v)
        if aa.startswith('date'): v = v[:10]
        f = '' if r[k] is None else str(r[k])
        ok = (v == f); say[fa][0] += ok; say[fa][1] += 1
        if not ok and len(uyusmaz) < 50: uyusmaz.append({'id':cid,'alan':fa,'dosya':f,'api':v})
sonuc['orneklem_n'] = len(orn); sonuc['api_bulunamayan'] = bulunamayan; sonuc['api_basarisiz'] = basarisiz
sonuc['alan_eslesme'] = {k:{'eslesen':v[0],'toplam':v[1],'oran':v[0]/v[1] if v[1] else None} for k,v in say.items()}
sonuc['uyusmaz_ornekler'] = uyusmaz
json.dump(sonuc, open(OUT/f"gerceklik_api_{sonuc['kontrol_zamani_utc'][:10]}.json",'w'), ensure_ascii=False, indent=1)
print(json.dumps({k:v for k,v in sonuc.items() if k not in ('aylik',)}, ensure_ascii=False, indent=1)[:4000])
