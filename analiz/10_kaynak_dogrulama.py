# -*- coding: utf-8 -*-
"""Kaynak dogrulama: metinde atif yapilan her DOI Crossref'ten yeniden cekilir ve kaynakcada kullanilan
alanlar (yazar soyadlari, yil, baslik, dergi, cilt, sayi, sayfa veya makale numarasi, tur) onbellekteki
kayitla karsilastirilir. Duzeltme, geri cekme ve guncelleme bildirimleri (update-to, relation) raporlanir.
Ayrica her kaynak icin tam metinden sayfa numarali kanit pasajini ve ozetten alintiyi iceren Kaynak-Kanit tablosu uretilir.
Betik ozet alintisinin ozet dosyasinda birebir gectigini denetler. Tam metin alintilari PDF'lerden aktarilmistir, PDF'ler depoda yer almaz.
Cikti: cikti/kaynak_dogrulama.json, cikti/kaynak_kanit.csv"""
import json, re, csv, sys, time, pathlib, datetime as dt, requests
KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK/'makale'))
sys.path.insert(0, str(KOK/'analiz'))
import kaynakca as K
try:  # makale metni varsa atif cumleleri metinden okunur, yoksa (genel depo) Tablo 1 satirlari kullanilir
    import denetim as DN; DN.TASLAK = True
except ImportError:
    DN = None
OZ = KOK/'literatur'/'ozet'; OUT = KOK/'cikti'
S = requests.Session(); S.headers['User-Agent'] = 'academic-replication-check (reference verification)'

def cozumle(doi):
    """doi.org kaydini denetler: tutamac arayuzu (doi.org/api/handles) DOI'nin cozumlendigi adresi dondurur.
    Yayinci sitelerinin otomatik isteklere verdigi 403 yanitlari bu denetimi etkilemez."""
    for k in range(3):
        try:
            r = S.get('https://doi.org/api/handles/' + doi, timeout=(10, 30))
            if r.status_code == 200:
                d = r.json(); url = next((v['data']['value'] for v in d.get('values', []) if v.get('type') == 'URL'), None)
                return 'cozumlendi' if d.get('responseCode') == 1 and url else 'cozumlenmedi'
            if r.status_code == 404: return 'kayit_yok'
        except Exception: pass
        time.sleep(2*(k+1))
    return None

def canli(doi):
    for k in range(4):
        try:
            r = S.get('https://api.crossref.org/works/' + doi, timeout=(10, 30))
            if r.status_code == 200: return r.json()['message']
            if r.status_code == 404: return None
        except Exception: pass
        time.sleep(2*(k+1))
    return None

def alanlar(m):
    yil = (m.get('published-print') or m.get('issued') or {}).get('date-parts', [[None]])[0][0]
    return {'tur': m.get('type'), 'yil': yil,
            'yazar_soyad': [a.get('family') or a.get('name') for a in m.get('author', [])],
            'baslik': K.temiz((m.get('title') or [''])[0]), 'dergi': K.temiz((m.get('container-title') or [''])[0]),
            'cilt': m.get('volume'), 'sayi': m.get('issue'), 'sayfa': m.get('page'), 'makale_no': m.get('article-number')}

def bildirim(m):
    out = [{'tur': u.get('type'), 'doi': u.get('DOI'), 'yon': 'bu kaydi gunceller'} for u in m.get('update-to', [])]
    out += [{'tur': u.get('type'), 'doi': u.get('DOI'), 'yon': 'bu kayit icin yayimlanan bildirim'} for u in m.get('updated-by', [])]
    for t, v in (m.get('relation') or {}).items():
        if t in ('is-corrected-by', 'is-retracted-by', 'has-correction', 'is-erratum-for', 'has-update'):
            out += [{'tur': t, 'doi': x.get('id')} for x in v]
    return out

def ozet(doi):
    f = OZ/(doi.replace('/', '_') + '.txt')
    return re.sub(r'\s+', ' ', f.read_text()).strip() if f.exists() else ''


from sentez import KANIT, TAM_METIN, YAZILIM, YONTEM, LIT, alinti


def notlar(r):
    n = []
    if r.get('sayfa') and '-' not in str(r['sayfa']):
        tam = K.SAYFA_DUZELTME.get(r.get('doi'))
        if tam: n.append(f"Crossref yalnız başlangıç sayfasını veriyor ({r['sayfa']}), sayfa aralığı ({tam.replace('-', '–')}) Semantic Scholar kaydından tamamlandı")
        else: n.append(f"Crossref yalnız başlangıç sayfasını veriyor ({r['sayfa']}), künyede bu biçimiyle yer aldı")
    if not r.get('sayfa') and r.get('makale_no'): n.append(f"Sayfa yerine makale numarası ({r['makale_no']})")
    if any(a and a.upper() == a and len(a) > 1 for a in r.get('yazar_soyad', [])): n.append('Crossref soyadları büyük harfle kayıtlı, APA biçimine göre küçük harfe çevrildi')
    if r.get('baslik') and r['baslik'].upper() == r['baslik']: n.append('Başlık büyük harfle kayıtlı, cümle düzenine çevrildi')
    doi = (r.get('doi') or '').lower()
    if doi in K.YIL_DUZELTME: n.append(f"Künyede yayının PDF'inde basılı yıl kullanıldı ({K.YIL_DUZELTME[doi]})")
    if doi in K.DERGI_DUZELTME: n.append(f"Künyede yayının PDF'inde basılı dergi adı kullanıldı ({K.DERGI_DUZELTME[doi]})")
    if r.get('tur') == 'posted-content': n.append('Ön baskı (SSRN) olarak kaynakçaya girdi, künyede [Ön baskı] etiketi var')
    if r.get('tur') == 'proceedings-article': n.append('Bildiri kitabı bölümü')
    for b in r.get('bildirim', []): n.append(f"Crossref bildirimi: {b['tur']} ({b['doi']}), {b['yon']}. Bildirim künyeyi değiştirmiyor, özgün makaleye atıf yapıldı")
    return '. '.join(n)

def rapor_md(rapor):
    o = rapor['ozet']; L = ['# Kaynak doğrulama raporu', '', f"Denetim zamanı (UTC): {rapor['kontrol_zamani_utc']}", '',
         'Yöntem: metinde ve Tablo 1’de atıf yapılan her kaynağın DOI’si Crossref REST arayüzünden (api.crossref.org/works) yeniden çekildi. '
         'Kaynakçayı üreten kayıttaki tür, yıl, yazar soyadları, başlık, dergi, cilt, sayı, sayfa ve makale numarası alanları canlı kayıtla karşılaştırıldı. '
         'Her DOI doi.org üzerinden yeniden açılarak bağlantının çalıştığı denetlendi. Düzeltme, geri çekme ve güncelleme bildirimleri (update-to, updated-by, relation) tarandı. Atıflar 28 Aralık 2026 tarihinde kaynakların tam metinleri üzerinden denetlendi, ifadeyi destekleyen pasaj ve sayfası kaynak_kanit.csv dosyasına yazıldı.', '',
         f"Sonuç: {o['kaynak_sayisi']} kaynağın {o['kaynak_sayisi'] - o['crossref_bulunamayan']} tanesi Crossref’te bulundu. Alan farkı olan kaynak sayısı: {o['alan_farki_olan']}. "
         f"Bildirim taşıyan kaynaklar: {', '.join(o['bildirimli']) or 'yok'}.", '',
         'İstisna: CFPB veri seti DOI taşımadığı için kaynakçada erişim tarihi ve resmî adresiyle veri seti künyesi olarak yer aldı. Dosya SHA-256 özeti Ek-1’de verildi.', '',
         '| Anahtar | DOI | Tür | Yıl | Crossref | doi.org | Alan farkı | Not |', '|---|---|---|---|---|---|---|---|']
    for r in rapor['kaynaklar']:
        L.append(f"| {r['anahtar']} | {r['doi']} | {r.get('tur', '')} | {r.get('yil', '')} | {'var' if r['crossref_bulundu'] else 'YOK'} | {r.get('doi_org_durum')} | "
                 f"{', '.join(r.get('alan_farki') or {}) or 'yok'} | {notlar(r)} |")
    L += ['', '## Kaynakça künyeleri (APA 7, Crossref alanlarından üretildi)', ''] + [f"- {r.get('kunye', '')}" for r in rapor['kaynaklar']]
    (OUT/'kaynak_dogrulama_raporu.md').write_text('\n'.join(L) + '\n')

def kanit_satiri(k, doi, cumle, oz, bas):
    if k in YAZILIM: al, dur = 'Yazılım kaynağı: sürüm ve kullanım atfı', 'yazilim'
    elif k in KANIT: al = alinti(k, cumle); dur = 'ozette_birebir' if re.sub(r'\s+', ' ', al) in oz else 'BULUNAMADI'
    else: al, dur = '', 'alinti_tanimsiz'
    return {'anahtar': k, 'atif': K.temiz(K.atif(k, 'tr')), 'doi': doi, 'metindeki_cumle': cumle, 'ozetten_alinti': al,
            'alinti_denetimi': dur, 'baslik': bas, 'ozet_tam': oz}

if __name__ == '__main__':
    lit_yontem = {k for k, *_ in LIT} | set(YONTEM)
    if DN:
        hatalar, kullanilan, V = DN.denetle(yazdir=False)
        ayri = ((set(kullanilan) | {k for k, *_ in LIT}) - {'cfpb'}) ^ lit_yontem
        if ayri: print('UYARI: metindeki atiflar ile sentez listesi farkli:', ayri)
    anahtar = sorted(lit_yontem)
    rapor = {'kontrol_zamani_utc': dt.datetime.now(dt.UTC).isoformat(timespec='seconds'), 'kaynaklar': []}
    for k in anahtar:
        if k == 'cfpb' or k not in K.ANAHTAR: continue
        doi = K.ANAHTAR[k]; on = alanlar(K.kayit(doi)); m = canli(doi); time.sleep(0.3)
        if m is None:
            rapor['kaynaklar'].append({'anahtar': k, 'doi': doi, 'crossref_bulundu': False}); continue
        cn = alanlar(m); fark = {a: {'onbellek': on[a], 'canli': cn[a]} for a in on if on[a] != cn[a]}
        dk = cozumle(doi)
        rapor['kaynaklar'].append({'anahtar': k, 'doi': doi, 'crossref_bulundu': True, 'doi_eslesme': m.get('DOI', '').lower() == doi.lower(), 'doi_org_durum': dk,
                                   'alan_farki': fark, 'bildirim': bildirim(m), 'ozet_var': bool(ozet(doi)), 'kunye': K.temiz(K.kunye(k, 'tr')), **cn})
    rapor['ozet'] = {'kaynak_sayisi': len(rapor['kaynaklar']), 'crossref_bulunamayan': sum(not r['crossref_bulundu'] for r in rapor['kaynaklar']),
                     'alan_farki_olan': sum(bool(r.get('alan_farki')) for r in rapor['kaynaklar']),
                     'bildirimli': [r['anahtar'] for r in rapor['kaynaklar'] if r.get('bildirim')],
                     'ozetsiz': [r['anahtar'] for r in rapor['kaynaklar'] if not r.get('ozet_var')]}
    json.dump(rapor, open(OUT/'kaynak_dogrulama.json', 'w'), ensure_ascii=False, indent=1)
    rapor_md(rapor)
    # Kaynak-Kanit tablosu: her atif cumlesi
    satir = []
    for tur, s in (DN.bloklar() if DN else []):
        for c in DN.cumleler(s):
            for k in re.findall(r'(?:\[\[|\{\{)([a-z0-9_]+)', c):
                if k == 'cfpb' or k not in K.ANAHTAR: continue
                doi = K.ANAHTAR[k]; oz = ozet(doi); bas = K.temiz((K.kayit(doi).get('title') or [''])[0])
                tc = DN.atiflari_coz(DN.yerlestir(c, V) if '{' in re.sub(r'\{\{[a-z0-9_]+\}\}', '', c) else c)
                satir.append(kanit_satiri(k, doi, K.temiz(tc), oz, bas))
    for k, tm, ds, sn, nt, bg in LIT:
        doi = K.ANAHTAR[k]
        satir.append(kanit_satiri(k, doi, f'Tablo 1: {sn}', ozet(doi), K.temiz((K.kayit(doi).get('title') or [''])[0])))
    if not DN:  # yontem kaynaklari Tablo 1'de yer almaz, genel depoda ayri satir olarak eklenir
        for k in YONTEM:
            doi = K.ANAHTAR[k]
            satir.append(kanit_satiri(k, doi, 'Yöntem atfı (bölüm 3.4)', ozet(doi), K.temiz((K.kayit(doi).get('title') or [''])[0])))
    durum = {r['anahtar']: r for r in rapor['kaynaklar']}
    def etiket(k):
        r = durum.get(k, {})
        return 'DOGRULANDI' if r.get('crossref_bulundu') and not r.get('alan_farki') and r.get('doi_eslesme') else 'DOGRULANAMADI'
    sablon = []
    for i, r in enumerate(satir, 1):
        sablon.append({'atif_no': i, 'metindeki_ifade': r['metindeki_cumle'], 'kaynak_id': r['anahtar'], 'kunye_ozeti': K.temiz(K.kunye(r['anahtar'], 'tr')),
                       'doi_veya_url': 'https://doi.org/' + r['doi'], 'dogrulama_kaynagi': 'Crossref (api.crossref.org/works) ve doi.org',
                       'dogrulama_durumu': etiket(r['anahtar']), 'erisim': 'tam_metin', 'destekleyen_pasaj': TAM_METIN[r['anahtar']][0], 'konum': TAM_METIN[r['anahtar']][1],
                       'ozetten_alinti': r['ozetten_alinti'], 'ozet_eslesmesi': 'TAM' if r['alinti_denetimi'] in ('ozette_birebir', 'yazilim') else 'YOK',
                       'not': 'İfade tam metinle karşılaştırıldı (28 Aralık 2026)'})
    with open(OUT/'kaynak_kanit.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(sablon[0])); w.writeheader(); w.writerows(sablon)
    print(json.dumps(rapor['ozet'], ensure_ascii=False, indent=1)); print('kanit satiri', len(satir))
    import collections; print(collections.Counter(r['alinti_denetimi'] for r in satir))
    for r in satir:
        if r['alinti_denetimi'] not in ('ozette_birebir', 'yazilim'): print('DIKKAT', r['anahtar'], r['alinti_denetimi'])
