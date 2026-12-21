"""Uji end-to-end pipeline Modul 08-12 dan kerapian repo.

Jalankan dari akar repo:  python3 -m pytest -q
Notebook Modul 08-12 harus sudah dieksekusi (bash scripts/run_pipeline.sh).
"""
import hashlib
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
RAW, INTERIM, PROCESSED, FINAL, DOCS, SRC = (ROOT / "data" / "raw", ROOT / "data" / "interim", ROOT / "data" / "processed",
                                              ROOT / "data" / "final", ROOT / "docs", ROOT / "src")
NOTEBOOKS_PIPELINE = ["08_cleaning", "09_transformasi", "10_dataset_final", "11_sqlite", "12_nosql_json"]   # nama mengikuti contoh dosen


def md5(path):
    h = hashlib.md5()
    h.update(Path(path).read_bytes())
    return h.hexdigest()


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def final_df():
    return pd.read_csv(FINAL / "dataset_kunjungan_surabaya_v1.0.1.csv")


@pytest.fixture()
def db():
    con = sqlite3.connect(FINAL / "kunjungan_surabaya.db")
    con.execute("PRAGMA foreign_keys = ON")
    yield con
    con.close()


# ---------------------------------------------------------------- data mentah
def test_raw_checksum_cocok_provenance():
    prov = pd.read_csv(ROOT / "provenance.csv", dtype=str)
    baris = prov[prov["path_lokal"] == "data/raw/banyaknya-wisman-wisnus-2026.csv"]
    assert len(baris) == 1
    assert md5(RAW / "banyaknya-wisman-wisnus-2026.csv") == baris["md5"].iloc[0] == "2658a38dff0ec62756fbd1147fd6914a"


def test_raw_cuaca_lengkap_365_hari():
    daily = json.loads((RAW / "open_meteo_surabaya_harian_2025.json").read_text(encoding="utf-8"))["daily"]
    assert len(daily["time"]) == 365


# ---------------------------------------------------------------- Modul 08
def test_modul08_kunjungan_bersih():
    d = pd.read_csv(INTERIM / "kunjungan_bersih.csv")
    assert d.shape == (352, 10)
    assert d["nama_destinasi"].nunique() == 16
    assert (d["nama_destinasi"] == d["nama_destinasi"].str.strip()).all()
    assert not d.duplicated(["nama_destinasi", "tahun", "bulan"]).any()
    assert int(d["diduga_salinan"].sum()) == 48
    assert (d[["wisnus", "wisman"]] >= 0).all().all()


def test_modul08_cuaca_bersih_dan_log():
    c = pd.read_csv(INTERIM / "cuaca_harian_bersih.csv", parse_dates=["tanggal"])
    assert len(c) == 365 and c.isna().sum().sum() == 0
    assert (c["sunshine_duration"] <= 24).all()          # sudah dalam jam, bukan detik
    log = pd.read_csv(DOCS / "cleaning_log.csv")
    assert len(log) >= 8 and {"langkah", "tindakan", "baris_terdampak", "alasan"} <= set(log.columns)


def test_modul08_cocok_dengan_hasil_uts():
    bersih = pd.read_csv(INTERIM / "kunjungan_bersih.csv")
    uts = pd.read_csv(PROCESSED / "gabungan.csv")
    a = bersih[bersih["tahun"] == 2025].groupby(["bulan"])[["wisnus", "wisman"]].sum()
    b = uts.groupby("bulan")[["wisnus", "wisman"]].sum()
    pd.testing.assert_frame_equal(a, b)


# ---------------------------------------------------------------- Modul 09
def test_modul09_dataset_transformasi():
    d = pd.read_csv(PROCESSED / "kunjungan_transformed.csv")
    assert d.shape == (192, 34)
    assert (d["total_kunjungan"] == d["wisnus"] + d["wisman"]).all()
    assert d["persen_wisman"].between(0, 100).all()
    assert d["jenis_wisata"].nunique() == 6 and set(d["musim"]) == {"Hujan", "Kemarau"}
    assert d.isna().sum()[lambda s: s > 0].to_dict() == {"pertumbuhan_mom_pct": 17}
    pq = pd.read_parquet(PROCESSED / "kunjungan_transformed.parquet")
    pd.testing.assert_frame_equal(pq, d, check_dtype=False)


def test_modul09_scaling_dapat_dibalik():
    d = pd.read_csv(PROCESSED / "kunjungan_transformed.csv")
    p = json.loads((DOCS / "scaler_params.json").read_text())
    for kol in ("total_kunjungan", "curah_hujan_mm"):
        mn, mx = p[kol]["minmax"]["min"], p[kol]["minmax"]["max"]
        mu, sd = p[kol]["zscore"]["mean"], p[kol]["zscore"]["std_ddof0"]
        assert np.allclose(d[f"{kol}_minmax"] * (mx - mn) + mn, d[kol], atol=(mx - mn) * 1e-6)
        assert np.allclose(d[f"{kol}_zscore"] * sd + mu, d[kol], atol=sd * 1e-6)


def test_modul09_wide_long_bolak_balik():
    wide = pd.read_csv(PROCESSED / "kunjungan_wide.csv")
    long = pd.read_csv(PROCESSED / "kunjungan_long.csv")
    d = pd.read_csv(PROCESSED / "kunjungan_transformed.csv")
    assert wide.shape == (16, 13) and long.shape == (192, 3)
    assert long["total_kunjungan"].sum() == d["total_kunjungan"].sum()
    mapping = json.loads((DOCS / "mapping_kategori.json").read_text(encoding="utf-8"))
    assert len(mapping["jenis_wisata"]["mapping"]) == 16 and len(mapping["musim"]["mapping"]) == 12


# ---------------------------------------------------------------- Modul 10
def test_modul10_metadata_dan_versi(final_df):
    meta = json.loads((DOCS / "metadata.json").read_text(encoding="utf-8"))
    assert meta["versi"] == "1.0.1" and meta["jumlah_record"] == len(final_df) == 192 and meta["jumlah_kolom"] == final_df.shape[1] == 34
    assert meta["checksum_sha256"] == sha256(ROOT / meta["berkas"])
    assert meta["penanggung_jawab"]["nim"] == "2501010024"
    assert any("data.go.id" in s["url"] for s in meta["sumber_data"])
    v100 = pd.read_csv(FINAL / "dataset_kunjungan_surabaya_v1.0.0.csv")
    assert list(v100.columns) == list(final_df.columns) and len(v100) == len(final_df)      # PATCH: struktur sama
    assert "[1.0.1]" in (DOCS / "CHANGELOG.md").read_text(encoding="utf-8")


def test_modul10_data_dictionary_lengkap(final_df):
    dd = pd.read_csv(DOCS / "data_dictionary.csv")
    assert list(dd["nama_kolom"]) == list(final_df.columns)
    for kol in ("definisi", "satuan", "sumber_kolom"):
        assert dd[kol].notna().all() and (dd[kol].astype(str).str.strip() != "").all()
    assert all(re.fullmatch(r"[a-z][a-z0-9_]*", c) for c in final_df.columns)


# ---------------------------------------------------------------- Modul 11
def test_modul11_isi_dan_integritas_db(db):
    n = {t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("ref_bulan", "destinasi", "periode_bulanan", "kunjungan_bulanan")}
    assert n == {"ref_bulan": 12, "destinasi": 16, "periode_bulanan": 12, "kunjungan_bulanan": 192}
    assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    indeks = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")]
    assert len(indeks) >= 3


def test_modul11_view_sama_dengan_dataset(db, final_df):
    v = pd.read_sql("SELECT nama_destinasi, bulan, wisnus, wisman, total_kunjungan FROM v_kunjungan_lengkap ORDER BY bulan, nama_destinasi", db)
    a = final_df.sort_values(["bulan", "nama_destinasi"]).reset_index(drop=True)[["nama_destinasi", "bulan", "wisnus", "wisman", "total_kunjungan"]]
    pd.testing.assert_frame_equal(v, a, check_dtype=False)


def test_modul11_sql_bisa_dibangun_ulang_dari_berkas_sql():
    con = sqlite3.connect(":memory:")
    con.executescript((SRC / "01_skema.sql").read_text(encoding="utf-8"))
    con.executescript((SRC / "02_muat_data.sql").read_text(encoding="utf-8"))
    con.execute("PRAGMA foreign_keys = ON")
    assert con.execute("SELECT COUNT(*) FROM kunjungan_bulanan").fetchone()[0] == 192
    assert con.execute("PRAGMA foreign_key_check").fetchall() == []
    total = con.execute("SELECT SUM(wisnus + wisman) FROM kunjungan_bulanan").fetchone()[0]
    assert total == pd.read_csv(FINAL / "dataset_kunjungan_surabaya_v1.0.1.csv")["total_kunjungan"].sum()
    con.close()


def test_modul11_semua_uji_constraint_ditolak():
    con = sqlite3.connect(":memory:")
    con.executescript((SRC / "01_skema.sql").read_text(encoding="utf-8"))
    con.executescript((SRC / "02_muat_data.sql").read_text(encoding="utf-8"))
    con.execute("PRAGMA foreign_keys = ON")
    uji = re.split(r"(?m)^-- UJI ", (SRC / "03_uji_constraint.sql").read_text(encoding="utf-8"))[1:]
    assert len(uji) >= 5
    for blok in uji:
        stmt = blok.split("\n", 1)[1].strip()
        with pytest.raises(sqlite3.IntegrityError):
            con.execute(stmt)
        con.rollback()
    con.close()


def test_modul11_kueri_analitik_jalan(db):
    kueri = re.split(r"(?m)^-- Q", (SRC / "04_query_analitik.sql").read_text(encoding="utf-8"))[1:]
    assert len(kueri) >= 5
    assert sum(" OVER (" in k for k in kueri) >= 1
    for k in kueri:
        hasil = pd.read_sql(k.split("\n", 1)[1].strip().rstrip(";"), db)
        assert len(hasil) > 0


# ---------------------------------------------------------------- Modul 12
def test_modul12_koleksi_json(db):
    nosql = FINAL / "nosql"
    dest = json.loads((nosql / "destinasi.json").read_text(encoding="utf-8"))
    cuaca = json.loads((nosql / "cuaca.json").read_text(encoding="utf-8"))
    kec = json.loads((nosql / "kecamatan.json").read_text(encoding="utf-8"))
    assert (len(dest), len(cuaca), len(kec)) == (16, 12, 31) and len(dest) + len(cuaca) + len(kec) >= 20
    assert all(len(d["kunjungan"]) == 12 for d in dest)
    assert len({tuple(sorted(d)) for d in dest}) >= 2                          # skema fleksibel
    assert len({d["_id"] for d in dest + cuaca + kec}) == 59                    # _id unik
    ids_cuaca = {c["_id"] for c in cuaca}
    assert all(k["cuaca_id"] in ids_cuaca for d in dest for k in d["kunjungan"])  # referensi valid
    total_sql = db.execute("SELECT SUM(wisnus + wisman) FROM kunjungan_bulanan").fetchone()[0]
    assert total_sql == sum(k["wisnus"] + k["wisman"] for d in dest for k in d["kunjungan"])
    assert sum(k["jumlah_kelurahan"] for k in kec) == 153


def test_modul12_pola_akses_dan_perbandingan_model():
    pola = pd.read_csv(DOCS / "pola_akses.csv")
    assert {"kode", "pola_akses", "frekuensi_asumsi", "dilayani_oleh", "alasan"} <= set(pola.columns)
    assert len(pola) >= 6 and pola["kode"].is_unique and pola["alasan"].notna().all()
    assert {"SQL", "JSON"} <= {x.split(" ")[0] for x in pola["dilayani_oleh"]}      # keduanya dipakai

    banding = pd.read_csv(DOCS / "perbandingan_model_dokumen.csv")
    assert len(banding) == 4 and set(banding["alternatif"]) == {"embedding", "referencing"}
    assert banding.groupby("relasi")["dipilih"].apply(lambda s: sorted(s) == ["tidak", "ya"]).all()   # satu dipilih, satu tidak, per relasi
    cuaca = banding[banding["relasi"] == "cuaca bulanan"].set_index("alternatif")
    assert cuaca.loc["embedding", "tempat_koreksi_satu_nilai_cuaca"] == 16 and cuaca.loc["referencing", "tempat_koreksi_satu_nilai_cuaca"] == 1
    kun = banding[banding["relasi"] == "kunjungan bulanan"].set_index("alternatif")
    assert kun.loc["embedding", "jumlah_dokumen"] == 16 and kun.loc["referencing", "jumlah_dokumen"] == 208
    assert (banding["ukuran_byte"] > 0).all()


# ---------------------------------------------------------------- struktur folder
def test_changelog_proyek_ada():
    """CHANGELOG.md = versi dataset (harus punya [Belum Dirilis]); CHANGELOG_PROYEK.md = perubahan kode/struktur."""
    log = (DOCS / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [Belum Dirilis]" in log
    proyek = (DOCS / "CHANGELOG_PROYEK.md").read_text(encoding="utf-8")
    assert proyek.startswith("# CHANGELOG Proyek") and "## 2026-12-21" in proyek


def test_struktur_sesuai_contoh_dosen():
    """Folder dan nama berkas bagian P12 sama dengan contoh dosen (proyek_kunjugan_wisata_bali)."""
    for d in ("data/raw", "data/interim", "data/processed", "data/final", "docs", "src", "notebooks", "reports/figures", "logs"):
        assert (ROOT / d).is_dir(), f"folder {d} tidak ada"
    assert (ROOT / "README.md").is_file()
    assert [p.name for p in sorted((ROOT / "notebooks").glob("*.ipynb"))] == [f"{n}.ipynb" for n in NOTEBOOKS_PIPELINE]
    assert [p.name for p in sorted((ROOT / "src").glob("*.sql"))] == ["01_skema.sql", "02_muat_data.sql", "03_uji_constraint.sql", "04_query_analitik.sql"]


def test_readme_jalur_ada_dan_badge_colab():
    teks = (ROOT / "README.md").read_text(encoding="utf-8")
    jalur = set(re.findall(r"`((?:data|docs|src|notebooks|reports|logs|scripts|tests|latihan)/[A-Za-z0-9_./-]+)`", teks))
    hilang = sorted(j for j in jalur if not (ROOT / j.rstrip("/")).exists())
    assert jalur and not hilang, f"README menyebut jalur yang tidak ada: {hilang}"
    for n in NOTEBOOKS_PIPELINE:                                   # satu badge Colab per notebook, mengarah ke berkas yang ada
        assert f"colab.research.google.com/github/heyitsraditya/DataAcc/blob/main/notebooks/{n}.ipynb" in teks


# ---------------------------------------------------------------- notebook, kerapian, keamanan
def _cek_notebook(path, harus_berurutan=True):
    nb = json.loads(Path(path).read_text(encoding="utf-8"))
    kode = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert kode, f"{path.name}: tidak ada sel kode"
    for c in kode:
        assert c.get("execution_count") is not None, f"{path.name}: ada sel kode yang belum dijalankan"
        assert not any(o.get("output_type") == "error" for o in c.get("outputs", [])), f"{path.name}: ada output error"
    if harus_berurutan:
        urut = [c["execution_count"] for c in kode]
        assert urut == list(range(1, len(urut) + 1)), f"{path.name}: execution_count tidak berurutan (jalankan Run All dari awal)"


@pytest.mark.parametrize("nama", NOTEBOOKS_PIPELINE)
def test_notebook_pipeline_bersih_dan_berurutan(nama):
    _cek_notebook(ROOT / "notebooks" / f"{nama}.ipynb")


def test_notebook_uts_bersih():
    _cek_notebook(ROOT / "uts_dam.ipynb")


def test_notebook_latihan_event_budaya_bersih():
    for p in sorted((ROOT / "latihan" / "event_budaya" / "notebooks").glob("*.ipynb")):
        _cek_notebook(p, harus_berurutan=False)


def test_latihan_event_budaya_bisa_dijalankan_ulang(tmp_path):
    """Jalankan ulang Pertemuan 9 dan 10 pada SALINAN folder (berkas asli tidak berubah)."""
    salinan = tmp_path / "event_budaya"
    shutil.copytree(ROOT / "latihan" / "event_budaya", salinan)
    for nb in ("Pertemuan09_Transformasi_Data_EventBudaya", "Pertemuan10_Dataset_Final"):
        r = subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--output-dir", str(tmp_path / "hasil"),
                            "--ExecutePreprocessor.timeout=600", str(salinan / "notebooks" / f"{nb}.ipynb")],
                           capture_output=True, text=True, cwd=salinan / "notebooks")
        assert r.returncode == 0, r.stderr[-1500:]
    meta = json.loads((salinan / "docs" / "metadata.json").read_text(encoding="utf-8"))
    assert meta["jumlah_record"] == 150 and meta["checksum_sha256"] == sha256(salinan / meta["berkas"])


def test_tidak_ada_url_repo_lama_dan_rahasia():
    lama = []
    for p in (ROOT / "latihan").rglob("*"):
        if p.suffix in {".ipynb", ".md", ".py"}:
            src = p.read_text(encoding="utf-8")
            if "heyitsraditya/pertemuan_9" in src:
                lama.append(str(p.relative_to(ROOT)))
    assert not lama, f"masih menunjuk repo lama: {lama}"
    for nb in NOTEBOOKS_PIPELINE:
        teks = (ROOT / "notebooks" / f"{nb}.ipynb").read_text(encoding="utf-8")
        assert not re.search(r"(?i)(api[_-]?key|password|secret|token)\s*[=:]\s*['\"][^'\"]+['\"]", teks)
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    assert ".env" not in tracked


def test_verify_submission_uts_lulus():
    """Skrip verifikasi UTS (butuh berkas data/ dan docs/ sudah di-git add)."""
    r = subprocess.run([sys.executable, "scripts/verify_submission.py"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2500:]
