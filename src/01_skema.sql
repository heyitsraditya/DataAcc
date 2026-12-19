-- 01_skema.sql — skema basis data SQLite untuk dataset kunjungan wisata Kota Surabaya 2025
-- Modul 11, BIFP-243 Akuisisi dan Manajemen Data.
-- Jalankan dengan: PRAGMA foreign_keys = ON (SQLite menonaktifkannya secara bawaan untuk tiap koneksi).

PRAGMA foreign_keys = ON;

DROP VIEW  IF EXISTS v_kunjungan_lengkap;
DROP TABLE IF EXISTS kunjungan_bulanan;
DROP TABLE IF EXISTS periode_bulanan;
DROP TABLE IF EXISTS destinasi;
DROP TABLE IF EXISTS ref_bulan;

-- Referensi bulan: nama, kuartal, dan musim hanya bergantung pada nomor bulan (bukan pada tahun atau destinasi).
CREATE TABLE ref_bulan (
    bulan       INTEGER PRIMARY KEY CHECK (bulan BETWEEN 1 AND 12),
    nama_bulan  TEXT    NOT NULL UNIQUE,
    kuartal     INTEGER NOT NULL CHECK (kuartal BETWEEN 1 AND 4),
    musim       TEXT    NOT NULL CHECK (musim IN ('Hujan', 'Kemarau'))
);

-- Entitas destinasi: 16 destinasi wisata, tiap destinasi satu jenis.
CREATE TABLE destinasi (
    id_destinasi    INTEGER PRIMARY KEY,
    nama_destinasi  TEXT NOT NULL UNIQUE
                    CHECK (length(nama_destinasi) > 0 AND nama_destinasi = trim(nama_destinasi)),
    jenis_wisata    TEXT NOT NULL
                    CHECK (jenis_wisata IN ('Museum', 'Rekreasi', 'Ziarah', 'Situs sejarah', 'Ruang publik', 'Tur kota'))
);

-- Fakta tingkat bulan: cuaca dan penanda kualitas berlaku untuk seluruh destinasi pada bulan itu.
CREATE TABLE periode_bulanan (
    tahun               INTEGER NOT NULL CHECK (tahun BETWEEN 2000 AND 2100),
    bulan               INTEGER NOT NULL REFERENCES ref_bulan (bulan),
    diduga_salinan      INTEGER NOT NULL DEFAULT 0 CHECK (diduga_salinan IN (0, 1)),
    suhu_rata2_c        REAL    NOT NULL,
    suhu_maks_c         REAL    NOT NULL,
    suhu_min_c          REAL    NOT NULL,
    curah_hujan_mm      REAL    NOT NULL CHECK (curah_hujan_mm >= 0),
    jam_hujan           REAL    NOT NULL CHECK (jam_hujan >= 0),
    hari_hujan          INTEGER NOT NULL CHECK (hari_hujan BETWEEN 0 AND 31),
    sinar_matahari_jam  REAL    NOT NULL CHECK (sinar_matahari_jam >= 0),
    angin_maks_kmh      REAL    NOT NULL CHECK (angin_maks_kmh >= 0),
    PRIMARY KEY (tahun, bulan),
    CHECK (suhu_min_c <= suhu_rata2_c AND suhu_rata2_c <= suhu_maks_c)
);

-- Fakta kunjungan: satu baris per destinasi per bulan.
CREATE TABLE kunjungan_bulanan (
    id_kunjungan  INTEGER PRIMARY KEY,
    id_destinasi  INTEGER NOT NULL REFERENCES destinasi (id_destinasi),
    tahun         INTEGER NOT NULL,
    bulan         INTEGER NOT NULL,
    wisnus        INTEGER NOT NULL CHECK (typeof(wisnus) = 'integer' AND wisnus >= 0),
    wisman        INTEGER NOT NULL CHECK (typeof(wisman) = 'integer' AND wisman >= 0),
    pencilan_iqr  INTEGER NOT NULL DEFAULT 0 CHECK (pencilan_iqr IN (0, 1)),
    UNIQUE (id_destinasi, tahun, bulan),
    FOREIGN KEY (tahun, bulan) REFERENCES periode_bulanan (tahun, bulan)
);

-- Indeks untuk join dan filter yang sering dipakai
CREATE INDEX idx_kunjungan_periode ON kunjungan_bulanan (tahun, bulan);
CREATE INDEX idx_kunjungan_wisman  ON kunjungan_bulanan (wisman);
CREATE INDEX idx_destinasi_jenis   ON destinasi (jenis_wisata);
CREATE INDEX idx_periode_curah     ON periode_bulanan (curah_hujan_mm);

-- Tampilan denormalisasi untuk analisis; kolom turunan dihitung, bukan disimpan (menjaga 3NF).
CREATE VIEW v_kunjungan_lengkap AS
SELECT k.tahun, k.bulan, b.nama_bulan, b.kuartal, b.musim,
       d.nama_destinasi, d.jenis_wisata,
       k.wisnus, k.wisman, k.wisnus + k.wisman AS total_kunjungan,
       k.pencilan_iqr, p.diduga_salinan,
       p.suhu_rata2_c, p.curah_hujan_mm, p.hari_hujan
FROM kunjungan_bulanan k
JOIN destinasi       d ON d.id_destinasi = k.id_destinasi
JOIN periode_bulanan p ON p.tahun = k.tahun AND p.bulan = k.bulan
JOIN ref_bulan       b ON b.bulan = k.bulan;
