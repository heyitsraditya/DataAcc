#!/usr/bin/env bash
# Menghapus keluaran turunan Modul 08-12 agar pipeline bisa dibuktikan berjalan dari nol.
# TIDAK menyentuh: data/raw, provenance.csv, uts_dam.ipynb, dan berkas hasil UTS di data/processed
# (gabungan*.csv, kunjungan_bersih_bertanda.csv, cuaca_*_surabaya.csv, kecamatan_surabaya.csv).
set -euo pipefail
cd "$(dirname "$0")/.."

rm -rf data/interim data/final reports
rm -f data/processed/kunjungan_transformed.csv data/processed/kunjungan_transformed.parquet \
      data/processed/kunjungan_wide.csv data/processed/kunjungan_long.csv
rm -f docs/cleaning_log.csv docs/mapping_kategori.json docs/scaler_params.json docs/catatan_transformasi.json \
      docs/data_dictionary.csv docs/metadata.json docs/CHANGELOG.md docs/erd.png \
      docs/pola_akses.csv docs/perbandingan_model_dokumen.csv
rm -f src/02_muat_data.sql
echo "Keluaran turunan Modul 08-12 dihapus."
