# CHANGELOG Proyek (kode dan struktur)

Berkas ini mencatat perubahan pada **kode, notebook, dan struktur proyek**. Perubahan **versi dataset**
(1.0.0, 1.0.1, dst.) dicatat terpisah di `docs/CHANGELOG.md`. Tanggal mengikuti riwayat commit dan hari
pengerjaan; tidak ada entri yang dimundurkan.

## 2026-12-21
### Ditambahkan
- `notebooks/10_dataset_final.ipynb`: butir verifikasi ke-14, yaitu `CHANGELOG.md` wajib memuat bagian `## [Belum Dirilis]` (verifikasi dokumentasi kini 14 butir, sebelumnya 13). Alasan: pemeriksaan isi folder Drive menemukan `CHANGELOG.md` tanpa bagian itu.
- Versi folder Drive (`Proyek_Kunjungan_Wisata_Surabaya`): sel pengaturan notebook 08-12 terhubung ke Google Drive (mount, salin ke disk lokal Colab, simpan hasil kembali ke Drive; `data/raw` tidak pernah ditimpa) dan sel penutup `simpan_ke_drive()`.
- `docs/CHANGELOG_PROYEK.md` (berkas ini) dan uji `test_changelog_proyek_ada`.
### Catatan
- Data tidak berubah, jadi versi dataset tetap 1.0.1.

## 2026-12-20
### Ditambahkan
- Modul 12: tabel pola akses (`docs/pola_akses.csv`), perbandingan model embedding vs referencing (`docs/perbandingan_model_dokumen.csv`), dan argumentasi SQL vs NoSQL berbasis pola akses.
### Diubah
- Struktur folder disesuaikan dengan contoh dosen (`data/raw`, `interim`, `processed`, `final`, `docs`, `src`, `notebooks`, `reports/figures`, `logs`); notebook diberi nomor 08-12; README ditulis ulang; ditambah `logs/pipeline_run.log` dan uji struktur.

## 2026-12-19
### Ditambahkan
- Repo UTS dan repo praktikum digabung menjadi satu repo `DataAcc`; pipeline Modul 08-12 (cleaning, transformasi, dataset final, SQLite, NoSQL JSON) beserta uji otomatis dan `scripts/run_pipeline.sh`.

## 2026-12-10
### Ditambahkan
- Notebook Pertemuan 10 dipindah ke `notebooks/` dengan hasil run: dataset v1.0.0 dan v1.0.1, data dictionary, metadata, dan `docs/CHANGELOG.md`.
