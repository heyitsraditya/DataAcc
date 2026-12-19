# CHANGELOG Dataset Kunjungan Wisata Surabaya

Format mengikuti Keep a Changelog; versi mengikuti Semantic Versioning (MAJOR.MINOR.PATCH).

## [1.0.1] - 2026-12-19
### Diperbaiki
- Kolom hasil scaling (`*_minmax`, `*_zscore`) dibulatkan dari 6 ke 4 desimal (730 nilai berubah) agar berkas lebih ringkas.
- Struktur kolom tidak berubah (PATCH). Parameter scaling di `docs/scaler_params.json` tetap sama.

## [1.0.0] - 2026-12-19
### Ditambahkan
- Rilis awal: 192 record, 34 kolom, periode Januari-Desember 2025, 16 destinasi.
- Fitur turunan Modul 09 (lihat `docs/catatan_transformasi.json`) dan mapping kategori (`docs/mapping_kategori.json`).
- Data dictionary, metadata, dan cleaning log.

### Catatan
- `diduga_salinan` menandai 32 baris pada 2025 (Juli dan November) yang angkanya identik dengan bulan lain; nilai tidak diubah.
- `pertumbuhan_mom_pct` kosong pada 17 baris (Januari dan bulan sebelumnya 0); kosong ini disengaja.
- Lisensi sumber data.go.id tidak dicantumkan penerbit; pemakaian dibatasi akademik non-komersial.

## [Belum Dirilis]
### Skenario MINOR (1.0.1 -> 1.1.0)
- Menambah data Januari-Oktober 2026 (baris bertambah) atau kolom baru; kompatibel dengan pengguna lama.

### Skenario MAJOR (1.1.0 -> 2.0.0)
- `wisnus` dan `wisman` diganti nama menjadi `n_wisnus` dan `n_wisman`; tidak kompatibel dengan kode pengguna lama.
