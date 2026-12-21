# DataAcc — Proyek Kunjungan Wisata Surabaya (BIFP-243)

Akuisisi dan Manajemen Data · Program Studi Informatika INSTIKI · Dosen: Dr. I Gede Totok Suryawan, S.Kom., M.T.

| | |
|---|---|
| Nama | I Gede Raditya Ananda Putra |
| NIM | 2501010024 |

Proyek ini membawa **data publik nyata** dari akuisisi (UTS) sampai dataset final yang tersimpan di SQLite dan dokumen JSON (Modul 08–12). Sumber, lisensi, tanggal akses, dan checksum tiap berkas mentah ada di `provenance.csv`. Tidak ada data pribadi.

## Struktur direktori

Bagian Modul 08–12 mengikuti susunan folder contoh dosen (`data/{raw,interim,processed,final}`, `docs`, `src`, `notebooks`, `reports/figures`, `logs`).

```
DataAcc/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                data mentah, READ-ONLY (17 berkas, checksum di provenance.csv)
│   ├── interim/            ← diisi notebook 08
│   ├── processed/          ← diisi notebook 09 (+ berkas hasil UTS yang menjadi masukan)
│   └── final/              ← diisi notebook 10, 11, 12 (CSV v1.0.0 dan v1.0.1, SQLite, nosql/*.json)
├── docs/                   cleaning_log, mapping, scaler, data_dictionary, metadata, CHANGELOG, erd.png,
│                           pola_akses.csv, perbandingan_model_dokumen.csv
├── src/                    01_skema.sql … 04_query_analitik.sql
├── notebooks/              08_cleaning → 09_transformasi → 10_dataset_final → 11_sqlite → 12_nosql_json
├── reports/figures/        grafik hasil notebook 09
├── logs/                   pipeline_run.log (log eksekusi notebook 08–12 dan pytest)
│
├── scripts/                run_pipeline.sh, clean_derived.sh, verify_submission.py (alat bantu)
├── tests/                  uji otomatis (pytest)
├── latihan/event_budaya/   praktikum Pertemuan 9 dan 10
└── uts_dam.ipynb, provenance.csv, data_ethics_checklist.md, .env.example   bahan UTS
```

Berkas UTS dibiarkan di akar repo karena `uts_dam.ipynb` dan `scripts/verify_submission.py` memakai jalur relatif terhadap akar; memindahkannya akan merusak bukti pengerjaan UTS.

## Alur data

```
data/raw  ──08──►  data/interim  ──09──►  data/processed  ──10──►  data/final  ──11──►  kunjungan_surabaya.db
(read-only)        (bersih)               (transformasi)           (v1.0.0, v1.0.1)  └─12──►  nosql/*.json
```

| Notebook | Colab | Tugas | Keluaran utama |
|---|---|---|---|
| `08_cleaning` | [![Buka di Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/heyitsraditya/DataAcc/blob/main/notebooks/08_cleaning.ipynb) | cek checksum, profiling, rapikan spasi, tipe data, kolom konstan, duplikat, penanda bulan diduga disalin dan pencilan; cuaca JSON → tabel harian | `data/interim/kunjungan_bersih.csv`, `data/interim/cuaca_harian_bersih.csv`, `docs/cleaning_log.csv` |
| `09_transformasi` | [![Buka di Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/heyitsraditya/DataAcc/blob/main/notebooks/09_transformasi.ipynb) | gabung kunjungan 2025 × cuaca bulanan, mapping kategori eksplisit, 10 fitur turunan, wide ↔ long, scaling min-max vs z-score | `data/processed/kunjungan_transformed.csv`, `docs/mapping_kategori.json`, `docs/scaler_params.json` |
| `10_dataset_final` | [![Buka di Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/heyitsraditya/DataAcc/blob/main/notebooks/10_dataset_final.ipynb) | data dictionary, metadata, versioning 1.0.0 → 1.0.1, CHANGELOG, verifikasi 14 butir | `data/final/dataset_kunjungan_surabaya_v1.0.0.csv`, `data/final/dataset_kunjungan_surabaya_v1.0.1.csv`, `docs/data_dictionary.csv`, `docs/metadata.json`, `docs/CHANGELOG.md` |
| `11_sqlite` | [![Buka di Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/heyitsraditya/DataAcc/blob/main/notebooks/11_sqlite.ipynb) | normalisasi ke 4 tabel, PK/FK, 16 `CHECK`, 4 indeks, 11 uji pelanggaran, 6 kueri (fungsi jendela), ERD | `data/final/kunjungan_surabaya.db`, `src/01_skema.sql`, `src/02_muat_data.sql`, `src/03_uji_constraint.sql`, `src/04_query_analitik.sql`, `docs/erd.png` |
| `12_nosql_json` | [![Buka di Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/heyitsraditya/DataAcc/blob/main/notebooks/12_nosql_json.ipynb) | pola akses (SQL vs NoSQL), embedding vs referencing berdampingan, 59 dokumen JSON, validasi, CRUD, 4 agregasi, ekspor hibrida dari SQLite | `data/final/nosql/destinasi.json`, `data/final/nosql/cuaca.json`, `data/final/nosql/kecamatan.json`, `docs/pola_akses.csv`, `docs/perbandingan_model_dokumen.csv` |

Ringkasan hasil: dataset final 192 baris × 34 kolom (16 destinasi × 12 bulan, 2025); SQLite 4 tabel ternormalisasi (12 + 16 + 12 + 192 baris) dengan primary/foreign key, CHECK constraint, indeks, dan 1 view; koleksi JSON 59 dokumen (16 destinasi, 12 cuaca, 31 kecamatan). Perubahan versi dataset (v1.0.0 → v1.0.1) dicatat di `docs/CHANGELOG.md`. Perubahan kode dan struktur proyek dicatat di `docs/CHANGELOG_PROYEK.md`.

### Pemetaan ke Tugas Pertemuan 12 (notebook `12_nosql_json`)

| Butir tugas | Letak jawaban |
|---|---|
| 1. Dua alternatif struktur dokumen (*embedding* dan *referencing*) dengan argumentasi pola akses | Langkah 1 (pola akses P1–P7, matriks SQL vs NoSQL) dan Langkah 2 (kedua alternatif dibangun dan diukur untuk kunjungan dan cuaca) |
| 2. CRUD lengkap pada minimal 20 dokumen dengan skema bervariasi | Langkah 4 (59 dokumen: `destinasi` punya 4 bentuk kunci, `kecamatan` berskema berbeda); validasi di Langkah 3 |
| 3. Minimal 3 agregasi, salah satunya `$unwind`/`$lookup` atau padanannya | Langkah 5 (4 agregasi; `json_normalize(record_path=...)` sebagai `$unwind`, `merge` sebagai `$lookup`) |
| 4. Arsitektur penyimpanan hibrida untuk mini project | Langkah 6 (data → SQL atau JSON beserta pola akses dan alasan; ekspor SQLite → JSON dibuktikan identik) |

## Menjalankan

### Komputer lokal
```bash
pip install -r requirements.txt
bash scripts/run_pipeline.sh            # notebook 08-12 + pytest, dicatat di logs/pipeline_run.log
bash scripts/run_pipeline.sh --clean    # sama, tetapi hapus dulu semua keluaran turunan (bukti jalan dari nol)
python3 scripts/verify_submission.py    # pemeriksaan UTS (berkas di data/ dan docs/ harus sudah di-git add)
```
Notebook Modul 08–12 hanya memakai berkas yang sudah ada di repo, jadi **tidak butuh internet atau API key**.

### SQLite di terminal (Mac/Linux)
macOS sudah menyertakan `sqlite3`. Dari akar repo, perintah berikut sudah diuji dengan SQLite 3.45.1:

```bash
# buka database yang sudah jadi (mode baca-saja), lalu .tables / .schema / .quit
sqlite3 -readonly data/final/kunjungan_surabaya.db

# jalankan 6 kueri analitik dan tampilkan sebagai tabel
sqlite3 -header -column data/final/kunjungan_surabaya.db < src/04_query_analitik.sql

# bangun database baru dari nol (tidak menyentuh database di data/final)
rm -f /tmp/uji.db
sqlite3 /tmp/uji.db < src/01_skema.sql && sqlite3 /tmp/uji.db < src/02_muat_data.sql

# 11 pelanggaran sengaja: harus muncul 11 pesan "constraint failed" dan jumlah baris tetap 192
( echo "PRAGMA foreign_keys = ON;"; cat src/03_uji_constraint.sql ) | sqlite3 /tmp/uji.db
sqlite3 /tmp/uji.db "SELECT count(*) FROM kunjungan_bulanan;"
```
Di dalam shell `sqlite3`, `.headers on` dan `.mode column` merapikan tampilan, `.read src/04_query_analitik.sql` menjalankan berkas. Fungsi jendela (`RANK() OVER`) membutuhkan SQLite 3.25 atau lebih baru.

### Google Colab
1. Klik badge **Buka di Colab** pada tabel di atas. Sel pertama otomatis meng-*clone* repo (cabang `main` terbaru) ke `/content/DataAcc` bila folder `data/raw` belum ada, jadi Google Drive tidak diperlukan.
2. Pilih **Runtime → Run all** pada runtime baru dan jalankan **berurutan** 08 → 12, karena tiap notebook membaca keluaran notebook sebelumnya.
3. Untuk menyimpan hasil run itu ke repo: **File → Save a copy in GitHub**, isi repositori `heyitsraditya/DataAcc`, cabang `main`, dan *File path* persis seperti di tabel (misalnya `notebooks/08_cleaning.ipynb`) agar menimpa versi lama. Colab meminta izin GitHub satu kali, dan commit tercatat atas akun GitHub yang kamu pakai. Ulangi untuk 09–12.
4. Yang tersimpan hanya notebook beserta outputnya. Berkas hasil seperti `data/final/*` ada di mesin Colab sementara dan tidak ikut; itu tidak masalah karena keluarannya deterministik (dua kali dijalankan dari nol hasilnya identik) dan sudah ada di repo.
5. Setelah semuanya tersimpan, `git pull` lalu `python3 -m pytest -q`: uji memastikan setiap notebook tanpa error dan nomor eksekusinya berurutan.

> **`uts_dam.ipynb` jangan dijalankan ulang di dalam repo ini.** Notebook itu mengunduh ulang sumber dan menimpa `provenance.csv` serta tanggal akses; hasil yang tersimpan adalah bukti pengerjaan UTS.

## Aturan proyek
- `data/raw/` tidak diedit atau ditimpa; notebook 08 membuktikannya lewat checksum MD5 yang dibandingkan dengan `provenance.csv`.
- Tidak ada API key atau password di notebook; berkas `.env` tidak pernah di-commit (hanya `.env.example`).
- Nama berkas: huruf kecil dan garis bawah, nomor versi `vX.Y.Z` untuk dataset final. Nama berkas mentah dari sumber (misalnya `banyaknya-wisman-wisnus-2026.csv`) dipertahankan agar checksum dan provenance tetap cocok.

## Sumber data dan lisensi

| Sumber | Dipakai untuk | Lisensi |
|---|---|---|
| [data.go.id: Banyaknya Kunjungan Wisatawan Nusantara dan Mancanegara menurut Tempat Wisata](https://data.go.id/dataset/dataset/banyaknya-kunjungan-wisatawan-nusantara-dan-wisatawan-mancanegara-menurut-tempat-wisata-ta-2025) (Pemerintah Kota Surabaya), diunduh 17 November 2026, MD5 `2658a38dff0ec62756fbd1147fd6914a` | kunjungan 16 destinasi, 2025–Okt 2026 | tidak dicantumkan penerbit; status akses Terbuka; dipakai untuk keperluan akademik |
| [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | cuaca harian Kota Surabaya 2025 | CC BY 4.0 (atribusi wajib) |
| [Wikipedia ID: Daftar kecamatan dan kelurahan di Kota Surabaya](https://id.wikipedia.org/wiki/Daftar_kecamatan_dan_kelurahan_di_Kota_Surabaya) | 31 kecamatan (koleksi NoSQL) | CC BY-SA 4.0 |

Rincian etika akuisisi, provenance, dan ketidakcocokan metadata katalog ada di [`docs/UTS_README.md`](docs/UTS_README.md), `provenance.csv`, dan `data_ethics_checklist.md`.

## Catatan kualitas data
- Tiga bulan di data mentah punya angka identik di 15–16 dari 16 destinasi dengan bulan lain (Juli dan November 2025, Oktober 2026); ditandai `diduga_salinan`, **tidak dihapus**. Kesimpulan antar-bulan perlu hati-hati.
- Cuaca memakai satu titik koordinat untuk seluruh kota.
- Hanya tahun 2025 yang lengkap 12 bulan, sehingga dataset final berisi 192 baris (16 destinasi × 12 bulan).
- Data mentah di `data/raw/` tidak pernah diubah; checksum dibandingkan di awal dan akhir notebook 08 dan di `tests/`.

## Pengujian
`python3 -m pytest -q` memeriksa: checksum data mentah, jumlah dan isi hasil tiap modul, pembalikan scaling, kelengkapan dokumentasi data,
integritas SQLite (FK, constraint, view = dataset), pembangunan ulang DB dari berkas `.sql`, konsistensi SQL ↔ JSON, pola akses dan perbandingan model dokumen,
susunan folder sama dengan contoh dosen, jalur dan badge Colab di README, notebook tanpa error dan berurutan,
`latihan/event_budaya` bisa dijalankan ulang di salinan, tidak ada rahasia atau URL repo lama, dan `verify_submission.py` lulus.
