"""Tabel nasional Gold: seri utama dan pembanding berdampingan per periode (Tahap 6 - Gold)."""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FOLDER_GOLD = ROOT / "data/gold"
WILAYAH_INDONESIA = 9999
SERI_PROYEKSI = {"var2190", "var2191"}
SERI_UTAMA = ["var192", "var2190", "var2191"]
SERI_PEMBANDING = ["SI.POV.NAHC"]
SERI_AKTIF = SERI_UTAMA + SERI_PEMBANDING

PASANGAN = [
    {
        "id": "P1",
        "seri_kiri": "var192",
        "seri_kanan": "SI.POV.NAHC",
        "jenis": "selisih",
        "semester": "S1",
        "perlakuan": "selisih pembulatan WDI (K-014)",
    },
    {
        "id": "P2",
        "seri_kiri": "var2191",
        "seri_kanan": "var2190",
        "jenis": "konteks",
        "semester": "-",
        "perlakuan": "konteks, tanpa Indonesia (K-013)",
    },
]


def _filter_indonesia(df: pd.DataFrame) -> pd.Series:
    nama_norm = df["nama_wilayah"].fillna("").astype(str).str.strip().str.lower()
    kode_num = pd.to_numeric(df["wilayah_kode"], errors="coerce")
    return (kode_num == WILAYAH_INDONESIA) | (nama_norm.isin(["indonesia", "nasional"]))


def bangun_tabel_nasional_gold(silver: pd.DataFrame) -> pd.DataFrame:
    """Membentuk tabel nasional Gold: satu baris per periode x seri.

    Menampilkan seri utama (var192, var2190, var2191) dan seri pembanding (SI.POV.NAHC)
    berdampingan per periode, mencatat kolom asal_angka, aturan_agregasi, serta _berkas_raw.
    """
    d = silver.copy()
    d["periode"] = d["periode"].astype(str).str.strip()
    d["tahun"] = d["periode"].str.slice(0, 4)
    d["rincian_norm"] = d["rincian"].fillna("").astype(str).str.strip().str.lower()
    is_id = _filter_indonesia(d)

    # Peta seri pembanding WDI (SI.POV.NAHC) per tahun untuk disandingkan per periode
    wdi_nas = d[is_id & (d["seri_kode"] == "SI.POV.NAHC") & (d["rincian_norm"] == "total")].copy()
    wdi_map = (
        wdi_nas.sort_values("periode")
        .drop_duplicates(subset=["tahun"], keep="last")
        .set_index("tahun")[["nilai", "_berkas_raw"]]
        .rename(
            columns={
                "nilai": "nilai_pembanding_wdi",
                "_berkas_raw": "_berkas_raw_pembanding",
            }
        )
    )

    records = []

    # 1. Seri utama var192 (Persentase Penduduk Miskin): baris Indonesia rincian Jumlah
    s192 = d[is_id & (d["seri_kode"] == "var192") & (d["rincian_norm"].isin(["jumlah", "total"]))].copy()
    for _, r in s192.iterrows():
        records.append(
            {
                "periode": r["periode"],
                "tahun": r["tahun"],
                "jenis_periode": r.get("jenis_periode", "semester"),
                "seri_kode": "var192",
                "sumber": r.get("sumber", "bps"),
                "peran_seri": "seri_utama",
                "nilai_nasional": float(r["nilai"]) if pd.notna(r["nilai"]) else np.nan,
                "satuan": r.get("satuan", "persen"),
                "asal_angka": "baris_indonesia",
                "aturan_agregasi": (
                    "Mengambil langsung baris resmi INDONESIA (wilayah_kode=9999, rincian=Jumlah) "
                    "dari BPS tanpa agregasi ulang provinsi."
                ),
                "_berkas_raw": r.get("_berkas_raw", ""),
                "_sha256_raw": r.get("_sha256_raw", ""),
            }
        )

    # 2. Seri utama var2190 (Jumlah Desa Tertinggal): baris Indonesia atau agregat SUM provinsi
    s2190 = d[d["seri_kode"] == "var2190"].copy()
    s2190_id = s2190[is_id.loc[s2190.index] & (s2190["rincian_norm"].isin(["tidak ada", "jumlah", "total"]))]
    periode_tercover_2190 = set()

    for _, r in s2190_id.iterrows():
        periode_tercover_2190.add(r["periode"])
        records.append(
            {
                "periode": r["periode"],
                "tahun": r["tahun"],
                "jenis_periode": r.get("jenis_periode", "tahun"),
                "seri_kode": "var2190",
                "sumber": r.get("sumber", "bps"),
                "peran_seri": "seri_utama",
                "nilai_nasional": float(r["nilai"]) if pd.notna(r["nilai"]) else np.nan,
                "satuan": r.get("satuan", "desa"),
                "asal_angka": "baris_indonesia",
                "aturan_agregasi": (
                    "Mengambil langsung baris resmi INDONESIA (wilayah_kode=9999, rincian=Tidak ada) dari BPS."
                ),
                "_berkas_raw": r.get("_berkas_raw", ""),
                "_sha256_raw": r.get("_sha256_raw", ""),
            }
        )

    # Fallback agregat provinsi untuk periode var2190 yang tidak memiliki baris Indonesia
    s2190_prov = s2190[
        (~is_id.loc[s2190.index])
        & (~s2190["periode"].isin(periode_tercover_2190))
        & (s2190["rincian_norm"].isin(["tidak ada", "jumlah", "total"]))
    ]
    for per, grp in s2190_prov.groupby("periode"):
        berkas_gab = "; ".join(sorted(grp["_berkas_raw"].dropna().astype(str).unique()))
        sha_gab = "; ".join(sorted(grp["_sha256_raw"].dropna().astype(str).unique())) if "_sha256_raw" in grp else ""
        records.append(
            {
                "periode": str(per),
                "tahun": str(per)[:4],
                "jenis_periode": grp["jenis_periode"].iloc[0],
                "seri_kode": "var2190",
                "sumber": grp["sumber"].iloc[0],
                "peran_seri": "seri_utama",
                "nilai_nasional": float(grp["nilai"].sum(min_count=1)),
                "satuan": grp["satuan"].iloc[0],
                "asal_angka": "agregat",
                "aturan_agregasi": (
                    f"Agregat penjumlahan provinsi (SUM, bobot=1 per desa) dari {grp['wilayah_kode'].nunique()} "
                    "provinsi karena cacah desa bersifat aditif."
                ),
                "_berkas_raw": berkas_gab,
                "_sha256_raw": sha_gab,
            }
        )

    # 3. Seri utama var2191 (Persentase Desa Tertinggal): baris Indonesia rincian Jumlah, atau tanpa padanan
    s2191 = d[d["seri_kode"] == "var2191"].copy()
    s2191_id = s2191[is_id.loc[s2191.index] & (s2191["rincian_norm"].isin(["jumlah", "total"]))]
    periode_tercover_2191 = set()

    for _, r in s2191_id.iterrows():
        periode_tercover_2191.add(r["periode"])
        records.append(
            {
                "periode": r["periode"],
                "tahun": r["tahun"],
                "jenis_periode": r.get("jenis_periode", "tahun"),
                "seri_kode": "var2191",
                "sumber": r.get("sumber", "bps"),
                "peran_seri": "seri_utama",
                "nilai_nasional": float(r["nilai"]) if pd.notna(r["nilai"]) else np.nan,
                "satuan": r.get("satuan", "persen"),
                "asal_angka": "baris_indonesia",
                "aturan_agregasi": (
                    "Mengambil langsung baris resmi INDONESIA (wilayah_kode=9999, rincian=Jumlah) dari BPS."
                ),
                "_berkas_raw": r.get("_berkas_raw", ""),
                "_sha256_raw": r.get("_sha256_raw", ""),
            }
        )

    # Fallback jika ada periode var2191 tanpa baris Indonesia: nyatakan tidak punya padanan nasional
    s2191_prov = s2191[
        (~is_id.loc[s2191.index])
        & (~s2191["periode"].isin(periode_tercover_2191))
        & (s2191["rincian_norm"].isin(["jumlah", "total"]))
    ]
    for per, grp in s2191_prov.groupby("periode"):
        berkas_gab = "; ".join(sorted(grp["_berkas_raw"].dropna().astype(str).unique()))
        sha_gab = "; ".join(sorted(grp["_sha256_raw"].dropna().astype(str).unique())) if "_sha256_raw" in grp else ""
        records.append(
            {
                "periode": str(per),
                "tahun": str(per)[:4],
                "jenis_periode": grp["jenis_periode"].iloc[0],
                "seri_kode": "var2191",
                "sumber": grp["sumber"].iloc[0],
                "peran_seri": "seri_utama",
                "nilai_nasional": np.nan,
                "satuan": grp["satuan"].iloc[0],
                "asal_angka": "tidak_ada_padanan_nasional",
                "aturan_agregasi": (
                    "Tidak memiliki padanan nasional; BPS tidak menerbitkan baris 9999 pada periode ini dan "
                    "data mentah tidak memuat total seluruh desa per provinsi sebagai bobot penyebut."
                ),
                "_berkas_raw": berkas_gab,
                "_sha256_raw": sha_gab,
            }
        )

    # 4. Seri pembanding WDI (SI.POV.NAHC)
    for _, r in wdi_nas.iterrows():
        records.append(
            {
                "periode": r["periode"],
                "tahun": r["tahun"],
                "jenis_periode": r.get("jenis_periode", "tahun"),
                "seri_kode": "SI.POV.NAHC",
                "sumber": r.get("sumber", "wdi"),
                "peran_seri": "pembanding",
                "nilai_nasional": float(r["nilai"]) if pd.notna(r["nilai"]) else np.nan,
                "satuan": r.get("satuan", "persen"),
                "asal_angka": "pembanding",
                "aturan_agregasi": (
                    "Seri pembanding tingkat negara (Indonesia, kode 9999) dari World Bank WDI; "
                    "nilai kosong dipertahankan tanpa imputasi."
                ),
                "_berkas_raw": r.get("_berkas_raw", ""),
                "_sha256_raw": r.get("_sha256_raw", ""),
            }
        )

    df_gold = pd.DataFrame(records)
    urutan_seri = {kode: i for i, kode in enumerate(SERI_AKTIF)}
    df_gold["_urut_seri"] = df_gold["seri_kode"].map(urutan_seri).fillna(99)
    df_gold = (
        df_gold.sort_values(["periode", "_urut_seri"])
        .drop_duplicates(subset=["periode", "seri_kode"], keep="last")
        .drop(columns=["_urut_seri"])
        .reset_index(drop=True)
    )

    # Gabungkan seri pembanding berdampingan per periode berdasarkan tahun
    df_gold = df_gold.merge(wdi_map, on="tahun", how="left")
    df_gold["selisih_vs_pembanding"] = np.where(
        df_gold["satuan"] == "persen",
        df_gold["nilai_nasional"] - df_gold["nilai_pembanding_wdi"],
        np.nan,
    )

    FOLDER_GOLD.mkdir(parents=True, exist_ok=True)
    out_parquet = FOLDER_GOLD / "tabel_nasional.parquet"
    df_gold.to_parquet(out_parquet, index=False)
    print(f"Berhasil menyimpan: {out_parquet} ({len(df_gold)} baris)")

    return df_gold


def tabel_nasional(silver):
    """Matriks periode x seri untuk baris Indonesia dengan rincian total/jumlah (kompatibilitas Sprint 1)."""
    rincian_norm = silver["rincian"].fillna("").astype(str).str.strip().str.lower()
    is_indonesia = _filter_indonesia(silver)
    s = silver[
        is_indonesia
        & (rincian_norm.isin(["total", "jumlah", "tidak ada"]))
        & (silver["seri_kode"].isin(SERI_AKTIF))
    ]
    t = s.pivot_table(
        index="periode", columns="seri_kode", values="nilai", aggfunc="first"
    ).sort_index()
    out_csv = ROOT / "reports/tabel-nasional.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(out_csv, encoding="utf-8")
    return t


def irisan(silver, semester_utama="S1"):
    """Menyaring seri non-proyeksi dan mengambil semester utama (S1) tanpa merata-ratakan S1 & S2 (K-006)."""
    s = silver[~silver["seri_kode"].isin(SERI_PROYEKSI)].copy()
    if semester_utama:
        s = s[
            (s["jenis_periode"] == "tahun")
            | (
                (s["jenis_periode"] == "semester")
                & (s["periode"].astype(str).str.endswith(semester_utama))
            )
        ]
    s["tahun_irisan"] = s["periode"].astype(str).str.slice(0, 4)
    return s


def jalankan(silver):
    df_tabel_nasional = bangun_tabel_nasional_gold(silver)
    nas = tabel_nasional(silver)
    s_p1 = irisan(silver, semester_utama="S1")
    s_all = silver.copy()
    s_all["tahun_irisan"] = s_all["periode"].astype(str).str.slice(0, 4)

    hasil = []
    for pas in PASANGAN:
        sumber_df = s_all if pas["jenis"] == "konteks" else s_p1
        a = sumber_df[sumber_df["seri_kode"] == pas["seri_kiri"]]
        b = sumber_df[sumber_df["seri_kode"] == pas["seri_kanan"]]
        years = sorted(set(a["tahun_irisan"]) & set(b["tahun_irisan"]))
        hasil.append({
            "id": pas["id"],
            "kiri": pas["seri_kiri"],
            "kanan": pas["seri_kanan"],
            "jenis": pas["jenis"],
            "tahun": ", ".join(years),
            "jumlah_tahun": len(years),
            "semester": pas.get("semester", "-"),
            "perlakuan": pas["perlakuan"],
        })

    df_hasil = pd.DataFrame(hasil)

    baris_md = [
        "# Pasangan rekonsiliasi",
        "",
        "Dihasilkan `python pipeline.py` (`src/gold/nasional.py`).",
        "",
        "| id | kiri | kanan | jenis | tahun | jumlah_tahun | semester | perlakuan |",
        "|---|---|---|---|---|---:|---|---|",
    ]
    for _, r in df_hasil.iterrows():
        baris_md.append(
            f"| {r['id']} | {r['kiri']} | {r['kanan']} | {r['jenis']} | "
            f"{r['tahun']} | {r['jumlah_tahun']} | {r['semester']} | {r['perlakuan']} |"
        )
    baris_md.extend([
        "",
        "Tabel nasional Gold tersimpan di `data/gold/tabel_nasional.parquet` dan tabel `tabel_nasional` di `data/gold/gold.sqlite`.",
    ])

    out_md = ROOT / "reports/pasangan-rekonsiliasi.md"
    out_md.write_text("\n".join(baris_md) + "\n", encoding="utf-8")

    return {
        "tabel_nasional": df_tabel_nasional,
        "matriks_nasional": nas,
        "pasangan": df_hasil,
    }
