# DataAcc — Akuisisi dan Manajemen Data (BIFP-243)

Repositori praktikum **Akuisisi dan Manajemen Data**, Informatika INSTIKI. Dosen: Dr. I Gede Totok Suryawan, S.Kom., M.T.

| | |
|---|---|
| Nama | I Gede Raditya Ananda Putra |
| NIM | 2501010024 |

Semua pekerjaan kuliah ada di satu repo ini:

| Bagian | Isi | Lokasi |
|---|---|---|
| **UTS** | akuisisi data kunjungan wisata dan cuaca Kota Surabaya (CSV data.go.id, API Open-Meteo, scraping Wikipedia), etika, provenance, merge | `uts_dam.ipynb`, `data/raw/`, `data/processed/gabungan.csv`, `docs/UTS_README.md` |
| **Modul 08–12** | pipeline lanjutan di atas data UTS: pembersihan → transformasi → dataset final → SQLite → NoSQL (JSON) | `notebooks/08` … `notebooks/12`, `src/`, `data/interim`, `data/final` |
| **Latihan event budaya** | praktikum Pertemuan 9 dan 10 (transformasi dan dataset final) pada data event budaya Bali | `latihan/event_budaya/` |

## Alur data

```
data/raw  ──08──►  data/interim  ──09──►  data/processed  ──10──►  data/final  ──11──►  kunjungan_surabaya.db
(read-only)        (bersih)               (transformasi)           (v1.0.0, v1.0.1)  └─12──►  nosql/*.json
```

| Notebook | Tugas | Keluaran utama |
|---|---|---|
| `08_pembersihan_data` | cek checksum, profiling, rapikan spasi, tipe data, kolom konstan, duplikat, penanda bulan diduga disalin dan pencilan; cuaca JSON → tabel harian | `data/interim/kunjungan_bersih.csv`, `cuaca_harian_bersih.csv`, `docs/cleaning_log.csv` |
| `09_transformasi_data` | gabung kunjungan 2025 × cuaca bulanan, mapping kategori eksplisit, 10 fitur turunan, wide ↔ long, scaling min-max vs z-score | `data/processed/kunjungan_transformed.csv/.parquet`, `kunjungan_wide.csv`, `kunjungan_long.csv`, `docs/mapping_kategori.json`, `scaler_params.json` |
| `10_dataset_final` | data dictionary, metadata, versioning 1.0.0 → 1.0.1, CHANGELOG, verifikasi 13 butir | `data/final/dataset_kunjungan_surabaya_v1.0.x.csv`, `docs/data_dictionary.csv`, `metadata.json`, `CHANGELOG.md` |
| `11_sqlite` | normalisasi ke 4 tabel, PK/FK, 16 `CHECK`, 4 indeks, 11 uji pelanggaran, 6 kueri (fungsi jendela), ERD | `data/final/kunjungan_surabaya.db`, `src/01–04_*.sql`, `docs/erd.png` |
| `12_nosql_json` | 59 dokumen JSON, embedding vs referencing, validasi, CRUD, 4 agregasi, ekspor hibrida dari SQLite | `data/final/nosql/destinasi.json`, `cuaca.json`, `kecamatan.json` |

## Struktur repo

```
├── uts_dam.ipynb               # notebook UTS (sudah dijalankan; jangan dijalankan ulang di tempat)
├── notebooks/                  # Modul 08-12
├── scripts/
│   ├── verify_submission.py    # pemeriksaan kelengkapan UTS
│   ├── run_pipeline.sh         # jalankan Modul 08-12 lalu pytest
│   └── clean_derived.sh        # hapus keluaran turunan Modul 08-12
├── tests/test_pipeline.py      # uji otomatis (pytest)
├── src/                        # berkas SQL
├── data/{raw,interim,processed,final}/
├── docs/                       # dokumentasi data, ERD, bukti UTS
├── reports/figures/            # grafik
├── latihan/event_budaya/       # Pertemuan 9 dan 10
├── provenance.csv, data_ethics_checklist.md, .env.example, requirements.txt
```

## Menjalankan

### Komputer lokal
```bash
pip install -r requirements.txt
bash scripts/run_pipeline.sh            # notebook 08-12 + pytest
bash scripts/run_pipeline.sh --clean    # sama, tetapi hapus dulu semua keluaran turunan (bukti jalan dari nol)
python3 scripts/verify_submission.py    # pemeriksaan UTS (berkas di data/ dan docs/ harus sudah di-git add)
```
Notebook Modul 08–12 hanya memakai berkas yang sudah ada di repo, jadi **tidak butuh internet atau API key**.

### Google Colab
Buka notebook Modul 08–12 di Colab. Sel pertama otomatis meng-*clone* repo ke `/content/DataAcc` bila folder `data/raw` belum ada.
Jalankan **berurutan** (08 → 12) karena tiap notebook membaca keluaran notebook sebelumnya.

> **`uts_dam.ipynb` jangan dijalankan ulang di dalam repo ini.** Notebook itu mengunduh ulang sumber dan menimpa `provenance.csv` serta tanggal akses; hasil yang tersimpan adalah bukti pengerjaan UTS.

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
integritas SQLite (FK, constraint, view = dataset), pembangunan ulang DB dari berkas `.sql`, konsistensi SQL ↔ JSON, notebook tanpa error dan berurutan,
`latihan/event_budaya` bisa dijalankan ulang di salinan, tidak ada rahasia atau URL repo lama, dan `verify_submission.py` lulus.
