#!/usr/bin/env bash
# Butun adimlari sirayla calistirir. Kullanim: bash calistir.sh [--literatur | --ek]
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p veri cikti
if [ ! -f veri/complaints.parquet ]; then python analiz/parquet_yap.py "${ZIP:-veri/complaints.csv.zip}"; fi
python analiz/02_gerceklik_ic.py
python analiz/02b_yillik_sayim.py
python analiz/04_veri_hazirla.py
python analiz/06_analiz.py
python analiz/06b_ek_saglamlik.py
python analiz/06c_arac_denge.py
python analiz/06d_ppml.py
python analiz/07_kredi_raporlama.py
python analiz/08_sekiller.py
python analiz/09_guc_simulasyonu.py
if [ "${1:-}" = "--literatur" ]; then
  python analiz/03_literatur_tarama.py
  python analiz/03b_openalex_bulma.py
  python analiz/05_kaynak_indir.py
elif [ "${1:-}" = "--ek" ]; then
  python analiz/05_kaynak_indir.py --ek   # yalnizca literatur/ek_doi.txt listesindeki kaynaklar
fi
python analiz/10_kaynak_dogrulama.py
python analiz/11_veri_cikarma_formu.py
python analiz/01_gerceklik_api.py   # ag erisimi gerekir, yaklasik bir saat
