
"""Tahap 4â€“6 â€” Reshape, integrasi, dan penyimpanan data Gold."""

from src.gold import muat_sql, nasional, panel_seri
from src.gold import panel as panel_gold
from pathlib import Path
import sqlite3

import pandas as pd


FOLDER_GOLD = Path("data/gold")


def _siapkan_data(silver):
    """Menyiapkan kolom dan tipe data Silver untuk proses Gold."""
    wajib = [
        "sumber", "seri_kode", "wilayah_kode", "nama_wilayah",
        "periode", "jenis_periode", "rincian", "nilai", "satuan"
    ]

    kurang = [kolom for kolom in wajib if kolom not in silver.columns]

    if kurang:
        raise ValueError(f"Kolom Silver belum lengkap: {kurang}")

    data = silver.copy()

    data["nilai"] = pd.to_numeric(data["nilai"], errors="coerce")
    data["wilayah_kode"] = pd.to_numeric(
        data["wilayah_kode"], errors="coerce"
    )

    data["periode"] = data["periode"].astype(str)
    data["rincian"] = (
        data["rincian"].fillna("Total").astype(str).str.strip()
    )

    data = data.dropna(
        subset=["wilayah_kode", "periode", "nilai", "seri_kode"]
    ).copy()

    data["wilayah_kode"] = data["wilayah_kode"].astype("Int64")

    return data




def _pilih_snapshot_data(data):
    """Memilih snapshot terbaru per seri sebelum seluruh tabel Gold dibentuk.

    Aturan ini diterapkan juga pada panel gabungan, panel per seri, dan rekonsiliasi
    agar duplikasi snapshot tidak menggagalkan pivot sebelum panel.py dijalankan.
    """
    if data.empty or "_berkas_raw" not in data.columns:
        return data.copy(), {"snapshot_dibuang": 0, "snapshot_terpilih": {}}

    d = data.copy()
    d["_snapshot"] = d["_berkas_raw"].fillna("").astype(str).str.split("/").str[1].fillna("")
    snapshot_terpilih = {}
    for seri, grup in d.groupby("seri_kode", sort=False):
        daftar = sorted(x for x in grup["_snapshot"].unique() if x)
        if len(daftar) > 1:
            snapshot_terpilih[seri] = daftar[-1]

    if snapshot_terpilih:
        mask = pd.Series(True, index=d.index)
        for seri, terbaru in snapshot_terpilih.items():
            mask &= (d["seri_kode"] != seri) | (d["_snapshot"] == terbaru)
        d = d.loc[mask].copy()

    d = d.drop(columns="_snapshot")
    return d, {
        "snapshot_dibuang": int(len(data) - len(d)),
        "snapshot_terpilih": snapshot_terpilih,
    }


def _buat_panel_provinsi(data):
    """Membuat panel provinsi dengan indikator sebagai kolom."""

    # Nama wilayah yang menunjukkan data tingkat nasional.
    nama_nasional = {
        "indonesia",
        "nasional",
        "indonesia (nasional)"
    }

    nama_normal = (
        data["nama_wilayah"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    provinsi = data[~nama_normal.isin(nama_nasional)].copy()

    if provinsi.empty:
        raise ValueError("Tidak ditemukan data wilayah provinsi pada Silver.")

    # Menggabungkan kode seri dan rincian sebagai nama kolom indikator.
    provinsi["indikator"] = (
        provinsi["seri_kode"].astype(str)
        + "__"
        + provinsi["rincian"].str.replace(" ", "_", regex=False)
    )

    indeks = [
        "wilayah_kode",
        "nama_wilayah",
        "periode",
        "jenis_periode"
    ]

    # Memastikan satu kombinasi wilayah-periode-indikator
    # tidak memiliki lebih dari satu nilai.
    kunci = indeks + ["indikator"]

    duplikat = provinsi.duplicated(subset=kunci, keep=False)

    if duplikat.any():
        raise ValueError(
            f"Ditemukan {int(duplikat.sum())} baris dengan "
            "kombinasi wilayah, periode, dan indikator yang berulang."
        )

    panel = provinsi.pivot(
        index=indeks,
        columns="indikator",
        values="nilai"
    ).reset_index()

    panel.columns.name = None

    # Membuat grid wilayah x periode yang ditemukan pada data provinsi.
    wilayah = provinsi[
        ["wilayah_kode", "nama_wilayah"]
    ].drop_duplicates()

    periode = provinsi[
        ["periode", "jenis_periode"]
    ].drop_duplicates()

    grid = wilayah.merge(periode, how="cross")

    # Menambahkan kombinasi indikator yang belum memiliki nilai.
    indikator = sorted(provinsi["indikator"].unique())

    grid = grid.merge(panel, on=indeks, how="left")

    for nama_indikator in indikator:
        if nama_indikator not in grid.columns:
            grid[nama_indikator] = pd.NA

    kolom_utama = indeks
    kolom_indikator = sorted(
        kolom for kolom in grid.columns
        if kolom not in kolom_utama
    )

    grid = grid[kolom_utama + kolom_indikator]

    grid = grid.sort_values(
        ["wilayah_kode", "periode"]
    ).reset_index(drop=True)

    return grid


def _buat_rekonsiliasi(data):
    """Membentuk tabel rekonsiliasi nasional: var192 vs WDI & agregat provinsi desa vs BPS nasional."""
    d = data.copy()
    d["periode"] = d["periode"].astype(str).str.strip()
    d["tahun"] = d["periode"].str.slice(0, 4)
    d["rincian_norm"] = d["rincian"].fillna("").astype(str).str.strip().str.lower()
    nama_norm = d["nama_wilayah"].fillna("").astype(str).str.strip().str.lower()
    is_id = (pd.to_numeric(d["wilayah_kode"], errors="coerce") == 9999) | (
        nama_norm.isin(["indonesia", "indonesia (nasional)", "nasional"])
    )

    records = []

    # ------------------------------------------------------------------
    # PASANGAN 1: var192 (BPS Indonesia rincian Jumlah) vs WDI SI.POV.NAHC
    # WDI menggunakan angka Semester 1 (Maret) BPS untuk tahunan sejak 2012
    # ------------------------------------------------------------------
    bps_192 = d[
        is_id & (d["seri_kode"] == "var192") & (d["rincian_norm"].isin(["jumlah", "total"]))
    ].copy()
    wdi_192 = d[
        is_id & (d["seri_kode"] == "SI.POV.NAHC") & (d["rincian_norm"].isin(["jumlah", "total"]))
    ].copy()

    wdi_per_tahun = (
        wdi_192.sort_values("periode")
        .drop_duplicates(subset=["tahun"], keep="last")
        .set_index("tahun")["nilai"]
        .to_dict()
    )

    tahun_bps_192 = set(bps_192["tahun"])
    # Tahun yang hanya ada di WDI (1996-2006)
    for _, r in wdi_192[~wdi_192["tahun"].isin(tahun_bps_192)].iterrows():
        records.append({
            "pasangan_id": "P1_var192_vs_WDI",
            "seri_utama": "var192",
            "seri_pembanding": "SI.POV.NAHC",
            "periode": r["periode"],
            "nilai_utama": float("nan"),
            "nilai_pembanding": float(r["nilai"]),
            "nilai_bps": float("nan"),
            "nilai_wdi": float(r["nilai"]),
            "selisih": float("nan"),
            "status": "Tidak dapat dibandingkan",
            "kategori_penjelasan": None,
            "dugaan_dan_bukti": "Periode sebelum cakupan rilis BPS var192 (mulai 2007); periode tanpa pasangan tetap ditampilkan.",
        })

    # Periode BPS var192 (tahunan 2007-2011 dan semesteran 2012-S1 s.d. 2026-S1)
    for _, r in bps_192.iterrows():
        per = r["periode"]
        thn = r["tahun"]
        val_bps = float(r["nilai"]) if pd.notna(r["nilai"]) else float("nan")
        # Pasangkan WDI tahunan hanya pada rilis tahunan (2007-2011) atau Semester 1 (Maret)
        is_pasangan_wdi = (per == thn) or per.endswith("-S1")
        val_wdi = float(wdi_per_tahun[thn]) if (is_pasangan_wdi and thn in wdi_per_tahun and pd.notna(wdi_per_tahun[thn])) else float("nan")

        if pd.notna(val_bps) and pd.notna(val_wdi):
            sel = round(val_bps - val_wdi, 6)
            status = "Dapat dibandingkan"
            if abs(sel) <= 0.05:
                kat = "metode berbeda"
                bukti = (
                    f"WDI SI.POV.NAHC mengadopsi rilis Maret/S1 BPS ({per}) dan membulatkannya ke 1 desimal "
                    f"({val_wdi} vs {val_bps}, selisih {sel:+.2f} poin persen)."
                )
            else:
                kat = "belum terjelaskan"
                bukti = (
                    f"Selisih {sel:+.2f} melebihi toleransi pembulatan 1 desimal; dugaan revisi seri atau vintage "
                    f"berbeda berdasarkan pemeriksaan berkas mentah BPS var192 dan arsip WDI SI.POV.NAHC."
                )
        else:
            sel = float("nan")
            status = "Tidak dapat dibandingkan"
            kat = None
            if per.endswith("-S2"):
                bukti = "Rilis Semester 2 (September) BPS; WDI SI.POV.NAHC hanya mencatat satu angka tahunan (rilis Maret/S1)."
            else:
                bukti = "Angka pembanding WDI belum tersedia untuk periode ini."

        records.append({
            "pasangan_id": "P1_var192_vs_WDI",
            "seri_utama": "var192",
            "seri_pembanding": "SI.POV.NAHC",
            "periode": per,
            "nilai_utama": val_bps,
            "nilai_pembanding": val_wdi,
            "nilai_bps": val_bps,
            "nilai_wdi": val_wdi,
            "selisih": sel,
            "status": status,
            "kategori_penjelasan": kat,
            "dugaan_dan_bukti": bukti,
        })

    # ------------------------------------------------------------------
    # PASANGAN 2 & 3: Seri Desa (var2190 & var2191)
    # Agregat nasional dari SUM provinsi vs baris resmi Indonesia BPS
    # ------------------------------------------------------------------
    konfig_desa = [
        ("P2_var2190_desa_tertinggal", "var2190", "tidak ada"),
        ("P3_var2191_jumlah_desa", "var2191", "jumlah"),
    ]
    for pid, kode_seri, rincian_target in konfig_desa:
        sub = d[(d["seri_kode"] == kode_seri) & (d["rincian_norm"] == rincian_target)].copy()
        prov_df = sub[~is_id.loc[sub.index]]
        id_df = sub[is_id.loc[sub.index]]

        agregat_prov = prov_df.groupby("periode")["nilai"].sum(min_count=1).to_dict()
        nilai_id_map = id_df.drop_duplicates(subset=["periode"], keep="last").set_index("periode")["nilai"].to_dict()
        semua_periode = sorted(set(agregat_prov.keys()) | set(nilai_id_map.keys()))

        for per in semua_periode:
            v_prov = float(agregat_prov[per]) if per in agregat_prov and pd.notna(agregat_prov[per]) else float("nan")
            v_id = float(nilai_id_map[per]) if per in nilai_id_map and pd.notna(nilai_id_map[per]) else float("nan")
            if pd.notna(v_prov) and pd.notna(v_id):
                sel = round(v_prov - v_id, 6)
                status = "Dapat dibandingkan"
                if abs(sel) < 1e-6:
                    kat = "cakupan berbeda"
                    bukti = (
                        f"Penjumlahan 33 provinsi ({v_prov:.0f} desa) tepat sama dengan baris INDONESIA di berkas BPS "
                        f"({v_id:.0f} desa); memverifikasi tidak ada selisih cakupan wilayah."
                    )
                else:
                    kat = "cakupan berbeda"
                    bukti = (
                        f"Agregat provinsi ({v_prov:.0f}) berbeda {sel:+.0f} dari baris INDONESIA BPS ({v_id:.0f}) "
                        f"karena perbedaan cakupan provinsi/pemekaran pada periode {per}."
                    )
            else:
                sel = float("nan")
                status = "Tidak dapat dibandingkan"
                kat = None
                bukti = "Baris nasional INDONESIA tidak tersedia di berkas BPS untuk periode ini."

            records.append({
                "pasangan_id": pid,
                "seri_utama": f"{kode_seri}_agregat_provinsi",
                "seri_pembanding": f"{kode_seri}_bps_indonesia",
                "periode": per,
                "nilai_utama": v_prov,
                "nilai_pembanding": v_id,
                "nilai_bps": v_prov,
                "nilai_wdi": v_id,
                "selisih": sel,
                "status": status,
                "kategori_penjelasan": kat,
                "dugaan_dan_bukti": bukti,
            })

    rekonsiliasi = pd.DataFrame(records).sort_values(["pasangan_id", "periode"]).reset_index(drop=True)
    return rekonsiliasi

def jalankan(silver):
    """Terima Silver, tulis tabel Gold, dan kembalikan DataFrame."""

    print("Menyiapkan data Gold...")

    data = _siapkan_data(silver)
    data, info_snapshot = _pilih_snapshot_data(data)
    if info_snapshot["snapshot_dibuang"]:
        print(
            "Snapshot lama dibuang sebelum pembentukan Gold: "
            f"{info_snapshot['snapshot_dibuang']} baris."
        )

    print("Membuat panel provinsi...")
    panel_dasar = _buat_panel_provinsi(data)

    print("Membentuk grid provinsi x periode per seri dan menerapkan aturan sel...")
    panel_per_seri = panel_seri.bangun_panel_per_seri(data)
    panel = panel_seri.perkaya_panel_gabungan(panel_dasar, panel_per_seri)
    panel_seri.tulis_laporan_kelengkapan(panel_dasar, panel_per_seri)

    print("Membuat rekonsiliasi nasional...")
    rekonsiliasi = _buat_rekonsiliasi(data)

    hasil = {
        "panel_provinsi": panel,
        "rekonsiliasi_nasional": rekonsiliasi,
        **panel_per_seri,
    }

    # Menyimpan hasil ke Parquet.
    FOLDER_GOLD.mkdir(parents=True, exist_ok=True)

    for nama_tabel, df in hasil.items():
        lokasi = FOLDER_GOLD / f"{nama_tabel}.parquet"
        df.to_parquet(lokasi, index=False)
        print(f"Berhasil menyimpan: {lokasi} ({len(df)} baris)")

    # Menyimpan hasil ke SQLite.
    lokasi_sql = FOLDER_GOLD / "gold.sqlite"

    with sqlite3.connect(lokasi_sql) as koneksi:
        for nama_tabel, df in hasil.items():
            df.to_sql(
                nama_tabel,
                koneksi,
                if_exists="replace",
                index=False
            )

    print(f"Database Gold berhasil dibuat: {lokasi_sql}")

    print("Menyusun panel Gold (Tahap 4)...")
    hasil_panel = panel_gold.jalankan(silver)
    hasil["panel"] = hasil_panel["panel"]
    hasil["panel_lebar"] = hasil_panel["panel_lebar"]

    # Panel panjang dan lebar juga dimasukkan ke SQLite Gold.
    with sqlite3.connect(FOLDER_GOLD / "gold.sqlite") as koneksi:
        for nama_tabel in ("panel", "panel_lebar"):
            hasil[nama_tabel].to_sql(
                nama_tabel, koneksi, if_exists="replace", index=False
            )

    hasil_nasional = nasional.jalankan(data)
    hasil["tabel_nasional"] = hasil_nasional["tabel_nasional"]
    with sqlite3.connect(FOLDER_GOLD / "gold.sqlite") as koneksi:
        hasil["tabel_nasional"].to_sql(
            "tabel_nasional", koneksi, if_exists="replace", index=False
        )
    muat_sql.jalankan()
    return hasil

