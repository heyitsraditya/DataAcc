-- 04_query_analitik.sql — enam kueri analitik (JOIN, GROUP BY, dan fungsi jendela) untuk dataset kunjungan Surabaya 2025.
-- Format: baris "-- Q n | judul" diikuti satu kueri SELECT (diakhiri titik koma). Dijalankan dari notebook 11.

-- Q1 | Total kunjungan per destinasi beserta peringkat dan porsinya (RANK, JOIN, GROUP BY)
SELECT d.nama_destinasi, d.jenis_wisata,
       SUM(k.wisnus + k.wisman) AS total_kunjungan,
       RANK() OVER (ORDER BY SUM(k.wisnus + k.wisman) DESC) AS peringkat,
       ROUND(100.0 * SUM(k.wisnus + k.wisman) / SUM(SUM(k.wisnus + k.wisman)) OVER (), 2) AS persen_dari_total
FROM kunjungan_bulanan k
JOIN destinasi d ON d.id_destinasi = k.id_destinasi
GROUP BY d.id_destinasi
ORDER BY peringkat;

-- Q2 | Rata-rata kunjungan per destinasi-bulan menurut jenis wisata dan musim (JOIN empat tabel, GROUP BY)
SELECT d.jenis_wisata, b.musim,
       COUNT(*) AS jumlah_baris,
       ROUND(AVG(k.wisnus + k.wisman), 0) AS rata2_kunjungan
FROM kunjungan_bulanan k
JOIN destinasi d ON d.id_destinasi = k.id_destinasi
JOIN ref_bulan b ON b.bulan = k.bulan
GROUP BY d.jenis_wisata, b.musim
ORDER BY d.jenis_wisata, b.musim;

-- Q3 | Total kunjungan per bulan dan pertumbuhan terhadap bulan sebelumnya (LAG)
WITH bulanan AS (
    SELECT bulan, SUM(wisnus + wisman) AS total_kunjungan
    FROM kunjungan_bulanan
    GROUP BY bulan
)
SELECT bulan, total_kunjungan,
       LAG(total_kunjungan) OVER (ORDER BY bulan) AS total_bulan_lalu,
       ROUND(100.0 * (total_kunjungan - LAG(total_kunjungan) OVER (ORDER BY bulan))
             / LAG(total_kunjungan) OVER (ORDER BY bulan), 1) AS pertumbuhan_pct
FROM bulanan
ORDER BY bulan;

-- Q4 | Destinasi terlaris tiap bulan (ROW_NUMBER dengan PARTITION BY)
WITH berperingkat AS (
    SELECT k.bulan, d.nama_destinasi, k.wisnus + k.wisman AS total_kunjungan,
           ROW_NUMBER() OVER (PARTITION BY k.bulan ORDER BY k.wisnus + k.wisman DESC) AS urutan
    FROM kunjungan_bulanan k
    JOIN destinasi d ON d.id_destinasi = k.id_destinasi
)
SELECT bulan, nama_destinasi, total_kunjungan
FROM berperingkat
WHERE urutan = 1
ORDER BY bulan;

-- Q5 | Kunjungan menurut intensitas hujan bulan itu, tanpa bulan yang diduga disalin (JOIN, CASE, GROUP BY)
SELECT CASE WHEN p.hari_hujan >= 20 THEN '1. sering hujan (>= 20 hari)'
            WHEN p.hari_hujan >= 10 THEN '2. sedang (10-19 hari)'
            ELSE '3. jarang hujan (< 10 hari)' END AS intensitas_hujan,
       COUNT(DISTINCT p.bulan) AS jumlah_bulan,
       ROUND(AVG(k.wisnus + k.wisman), 0) AS rata2_kunjungan_per_destinasi
FROM kunjungan_bulanan k
JOIN periode_bulanan p ON p.tahun = k.tahun AND p.bulan = k.bulan
WHERE p.diduga_salinan = 0
GROUP BY intensitas_hujan
ORDER BY intensitas_hujan;

-- Q6 | Total kumulatif kunjungan per jenis wisata sepanjang tahun (SUM OVER dengan PARTITION BY)
WITH per_jenis AS (
    SELECT d.jenis_wisata, k.bulan, SUM(k.wisnus + k.wisman) AS total_bulan
    FROM kunjungan_bulanan k
    JOIN destinasi d ON d.id_destinasi = k.id_destinasi
    GROUP BY d.jenis_wisata, k.bulan
)
SELECT jenis_wisata, bulan, total_bulan,
       SUM(total_bulan) OVER (PARTITION BY jenis_wisata ORDER BY bulan) AS kumulatif
FROM per_jenis
WHERE jenis_wisata IN ('Museum', 'Rekreasi')
ORDER BY jenis_wisata, bulan;
