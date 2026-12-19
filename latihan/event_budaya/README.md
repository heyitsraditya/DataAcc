# Pertemuan 09: Transformasi Data Event Budaya Bali

Tugas mata kuliah **BIFP-243 Akuisisi dan Manajemen Data**, INSTIKI, Modul 09 *Transformasi Data*.
I Gede Raditya Ananda Putra, NIM 2501010024.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/heyitsraditya/DataAcc/blob/main/latihan/event_budaya/notebooks/Pertemuan09_Transformasi_Data_EventBudaya.ipynb)

## Tujuan
Mentransformasi `event_budaya_bersih.csv` (150 transaksi tiket event budaya, **data fiktif**) menjadi data siap analisis:
normalisasi kategori dengan mapping eksplisit, parsing tanggal, normalisasi teks, derived feature,
reshape WIDE/LONG, scaling (min-max vs z-score), dan pengecekan k-anonymity.
Setiap sel kode di notebook diawali penjelasan tujuan, alasan, dan hasil yang diharapkan.

## Struktur folder
```
data/
  interim/      event_budaya_bersih.csv (input, hanya dibaca)
  processed/    hasil transformasi (CSV + parquet)
docs/           mapping_kategori.json, scaler_params.json, catatan_transformasi.json
notebooks/      Pertemuan09_Transformasi_Data_EventBudaya.ipynb
reports/figures grafik hasil notebook (PNG)
requirements.txt
```

## Cara menjalankan
Secara lokal (dari akar repo):
```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/Pertemuan09_Transformasi_Data_EventBudaya.ipynb
```
Notebook juga bisa dibuka dengan Jupyter dari folder `notebooks/`, karena path dicari otomatis.

**Google Colab:** klik badge *Open in Colab* di atas, lalu *Runtime > Run all*. Notebook mengunduh CSV dari
repo ini (raw GitHub). Jika repo privat dan unduhan gagal, notebook meminta upload manual file `event_budaya_bersih.csv`.

## Output
| File | Isi |
|---|---|
| `data/processed/event_budaya_transformed.csv` / `.parquet` | Data transaksi lengkap + semua kolom baru |
| `data/processed/event_budaya_wide.csv` / `.parquet` | Tiket per event × asal pengunjung (format WIDE) |
| `data/processed/event_budaya_long.csv` / `.parquet` | Data yang sama dalam format LONG |
| `docs/mapping_kategori.json` | Mapping `jenis_tiket` & `asal_pengunjung`, kebijakan nilai tak dikenal, alasan keputusan |
| `docs/scaler_params.json` | Parameter min-max & z-score (+ contoh parameter data latih) |
| `docs/catatan_transformasi.json` | Log transformasi: sumber, kolom awal/akhir, langkah, verifikasi, timestamp |
| `reports/figures/*.png` | Grafik pendapatan per event, tiket per asal, perbandingan scaling |
