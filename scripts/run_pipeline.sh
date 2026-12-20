#!/usr/bin/env bash
# Menjalankan pipeline Modul 08 -> 12 dari awal sampai akhir, lalu menguji hasilnya.
# Pemakaian (dari akar repo):  bash scripts/run_pipeline.sh
# Opsi:  --clean   hapus dulu semua keluaran turunan Modul 08-12 (data mentah dan hasil UTS tidak disentuh)
# Seluruh keluaran dicatat di logs/pipeline_run.log.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p logs

jalankan() {
  echo "# Log eksekusi pipeline Modul 08-12 | mulai: $(date -Iseconds)"
  if [[ "${1:-}" == "--clean" ]]; then
    bash scripts/clean_derived.sh
  fi

  NOTEBOOKS=(08_cleaning 09_transformasi 10_dataset_final 11_sqlite 12_nosql_json)
  for nb in "${NOTEBOOKS[@]}"; do
    echo "=== Menjalankan notebooks/${nb}.ipynb ($(date +%H:%M:%S)) ==="
    python3 -m jupyter nbconvert --to notebook --execute --inplace \
      --ExecutePreprocessor.timeout=600 "notebooks/${nb}.ipynb"
  done

  echo "=== Menjalankan uji (pytest) ==="
  python3 -m pytest -q
  echo "# selesai: $(date -Iseconds)"
}

jalankan "$@" 2>&1 | tee logs/pipeline_run.log
