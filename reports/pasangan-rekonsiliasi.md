# Pasangan rekonsiliasi

Dihasilkan `python pipeline.py` (`src/gold/nasional.py`).

| id | kiri | kanan | jenis | tahun | jumlah_tahun | semester | perlakuan |
|---|---|---|---|---|---:|---|---|
| P1 | var192 | SI.POV.NAHC | selisih | 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 | 19 | S1 | selisih pembulatan WDI (K-014) |
| P2 | var2191 | var2190 | konteks | 2019, 2020, 2021 | 3 | - | konteks, tanpa Indonesia (K-013) |

Tabel nasional Gold tersimpan di `data/gold/tabel_nasional.parquet` dan tabel `tabel_nasional` di `data/gold/gold.sqlite`.
