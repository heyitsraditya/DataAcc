# CHANGELOG Dataset Event Budaya

Format mengikuti Keep a Changelog; versi mengikuti Semantic Versioning (MAJOR.MINOR.PATCH).

## [1.0.1] - 2026-12-10
### Diperbaiki
- Nilai kolom `pendapatan_per_menit` dibulatkan ke rupiah utuh (sebelumnya 2 desimal) atas permintaan pengelola event.
- Struktur kolom tidak berubah (PATCH).

## [1.0.0] - 2026-12-10
### Ditambahkan
- Rilis awal: 150 record, 38 kolom, periode 2026-03-01 s.d. 2026-08-26.
- 28 kolom turunan hasil transformasi Pertemuan 9 (lihat docs/catatan_transformasi.json).
- Data dictionary, metadata, dan peta nama kolom.

### Catatan
- `asal_pengunjung` dan `jenis_tiket` dinormalisasi lewat mapping eksplisit; nilai asli disimpan di kolom `_raw`.
- `hari_sejak_transaksi_sebelumnya` kosong pada transaksi pertama tiap event (5 baris), bukan data hilang.
- `hari_nyepi` dan `libur_nasional` selalu False pada cakupan data ini.
- `harga_satuan` tidak konsisten dengan `jenis_tiket`; data tidak diubah dan perlu konfirmasi ke pemilik data.

## [Belum Dirilis]
### Skenario MINOR (1.0.1 -> 1.1.0)
- Penambahan data tiket September-Oktober 2026 (record bertambah) atau kolom baru seperti `bulan_tahun`; kompatibel dengan pengguna lama.

### Skenario MAJOR (1.1.0 -> 2.0.0)
- Kolom `tanggal_event` dihapus dan `tanggal` diganti nama menjadi `tgl_event`; tidak kompatibel dengan kode pengguna lama.
