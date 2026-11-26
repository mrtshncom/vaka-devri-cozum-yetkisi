# -*- coding: utf-8 -*-
"""CFPB sikayet dosyasini (complaints.csv.zip) degistirmeden okuyup veri/complaints.parquet olarak yazar.
Tum sutunlar metin olarak okunur. Zip dosyasinin SHA-256 ozeti cikti/zip_sha256.txt dosyasina yazilir.
Kullanim: python analiz/parquet_yap.py [zip_yolu]   (varsayilan: veri/complaints.csv.zip)"""
import zipfile, hashlib, sys, pathlib
import pyarrow as pa, pyarrow.csv as pc, pyarrow.parquet as pq
KOK = pathlib.Path(__file__).resolve().parent.parent
ZIP = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else KOK/'veri'/'complaints.csv.zip'
(KOK/'veri').mkdir(exist_ok=True); (KOK/'cikti').mkdir(exist_ok=True)
h = hashlib.sha256()
with open(ZIP, 'rb') as f:
    for blok in iter(lambda: f.read(1 << 24), b''): h.update(blok)
(KOK/'cikti'/'zip_sha256.txt').write_text(f'{h.hexdigest()}  {ZIP.name}\n')
SUTUN = ["Date received", "Product", "Sub-product", "Issue", "Sub-issue", "Company public response", "Company", "State", "ZIP code",
         "Tags", "Submitted via", "Date sent to company", "Company response to consumer", "Timely response?", "Complaint ID"]
r = pc.open_csv(zipfile.ZipFile(ZIP).open('complaints.csv'), read_options=pc.ReadOptions(block_size=1 << 26),
                convert_options=pc.ConvertOptions(column_types={c: pa.string() for c in SUTUN}))
w = None; n = 0
for b in r:
    t = pa.Table.from_batches([b])
    if w is None: w = pq.ParquetWriter(KOK/'veri'/'complaints.parquet', t.schema, compression='zstd')
    w.write_table(t); n += t.num_rows
w.close(); print('satir', n, 'sha256', h.hexdigest())
