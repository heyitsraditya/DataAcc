#!/usr/bin/env bash
# Menjalankan pipeline Modul 08 -> 12 dari awal sampai akhir, lalu menguji hasilnya.
# Pemakaian (dari akar repo):  bash scripts/run_pipeline.sh
# Opsi:  --clean   hapus dulu semua keluaran turunan Modul 08-12 (data mentah dan hasil UTS tidak disentuh)
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ "${1:-}" == "--clean" ]]; then
  bash scripts/clean_derived.sh
fi

NOTEBOOKS=(08_pembersihan_data 09_transformasi_data 10_dataset_final 11_sqlite 12_nosql_json)
for nb in "${NOTEBOOKS[@]}"; do
  echo "=== Menjalankan notebooks/${nb}.ipynb ==="
  python3 -m jupyter nbconvert --to notebook --execute --inplace \
    --ExecutePreprocessor.timeout=600 "notebooks/${nb}.ipynb"
done

echo "=== Menjalankan uji (pytest) ==="
python3 -m pytest -q
