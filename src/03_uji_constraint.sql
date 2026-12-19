-- 03_uji_constraint.sql — 11 pernyataan yang SENGAJA melanggar aturan; semuanya harus ditolak oleh SQLite.
-- Format: baris "-- UJI n | jenis | penjelasan" diikuti satu pernyataan. Dijalankan dari notebook 11 dengan foreign_keys = ON.

-- UJI 1 | CHECK | jumlah wisatawan nusantara tidak boleh negatif
INSERT INTO kunjungan_bulanan (id_destinasi, tahun, bulan, wisnus, wisman) VALUES (1, 2025, 1, -5, 0);

-- UJI 2 | CHECK | bulan harus 1 sampai 12
INSERT INTO ref_bulan (bulan, nama_bulan, kuartal, musim) VALUES (13, 'Bulan Ketiga Belas', 5, 'Hujan');

-- UJI 3 | UNIQUE | pasangan (destinasi, tahun, bulan) sudah ada, tidak boleh ganda
INSERT INTO kunjungan_bulanan (id_destinasi, tahun, bulan, wisnus, wisman) VALUES (1, 2025, 1, 10, 1);

-- UJI 4 | FOREIGN KEY | destinasi 999 tidak ada
INSERT INTO kunjungan_bulanan (id_destinasi, tahun, bulan, wisnus, wisman) VALUES (999, 2025, 2, 10, 1);

-- UJI 5 | CHECK typeof | teks tidak boleh masuk ke kolom bilangan bulat
INSERT INTO kunjungan_bulanan (id_destinasi, tahun, bulan, wisnus, wisman) VALUES (1, 2025, 3, 'banyak', 1);

-- UJI 6 | CHECK IN | jenis wisata di luar daftar
INSERT INTO destinasi (nama_destinasi, jenis_wisata) VALUES ('KOLAM RENANG UJI', 'Kebun binatang');

-- UJI 7 | NOT NULL | jumlah wisatawan mancanegara tidak boleh kosong
INSERT INTO kunjungan_bulanan (id_destinasi, tahun, bulan, wisnus, wisman) VALUES (1, 2025, 4, 10, NULL);

-- UJI 8 | CHECK trim | nama destinasi tidak boleh berspasi di ujung (kasus asli di data mentah)
INSERT INTO destinasi (nama_destinasi, jenis_wisata) VALUES ('MUSEUM UJI ', 'Museum');

-- UJI 9 | CHECK antar-kolom | suhu minimum tidak boleh lebih tinggi dari suhu maksimum
INSERT INTO periode_bulanan (tahun, bulan, suhu_rata2_c, suhu_maks_c, suhu_min_c, curah_hujan_mm, jam_hujan, hari_hujan, sinar_matahari_jam, angin_maks_kmh)
VALUES (2024, 1, 27.0, 25.0, 30.0, 100, 50, 10, 200, 20);

-- UJI 10 | FOREIGN KEY saat hapus | destinasi yang masih punya data kunjungan tidak boleh dihapus
DELETE FROM destinasi WHERE id_destinasi = 1;

-- UJI 11 | CHECK IN | musim hanya Hujan atau Kemarau
UPDATE ref_bulan SET musim = 'Pancaroba' WHERE bulan = 1;
