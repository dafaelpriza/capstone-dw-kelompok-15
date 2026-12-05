# AI_LOG — Tim Cakrawal — Kelompok 15 (Kasus 15: Kemiskinan di Daerah Tertinggal)

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.
Bila seorang anggota tidak memakai AI, tulis satu baris pernyataan itu pada tabel log di bawah.

## Daftar Anggota & Tugas Komponen

| NIM | Nama | Komponen & Tugas Utama | Status AI_LOG |
|---|---|---|---|
| 124450033 | Afghanis Nursholehatunnisa | Transformasi dan panel; Analis Utama (aturan grid 38 provinsi K-012 s.d. K-015, src/gold/panel.py) | Menunggu isian anggota |
| 124450039 | Najwa Putri Yopu | Validasi dan dokumentasi; Penjaga Data dan Evaluasi (src/validasi/, 19 aturan validasi, dokumentasi kualitas) | Menunggu isian anggota |
| 124450042 | Helmy Surya Pratama | Profil dan pembersihan; Reproduksi dan Demo (profiling, outlier, patahan seri K-001 s.d. K-011, K-016, uji reproduksi) | Menunggu isian anggota |
| 124450067 | Ghiyats Thabularasa M | Integrasi, penyimpanan, dan skala; Koordinator (DDL SQL berkunci primer, DuckDB gudang.duckdb, rekonsiliasi nasional) | Terisi (3 entri) |
| 124450123 | Manuel Frederika | Ekstraksi dan lineage; Penjaga Data dan Evaluasi (pembaca BPS/WDI, pemetaan kode wilayah 4 digit K-016) | Menunggu isian anggota |
| 124450131 | Dafa Elpriza | Ekstraksi dan lineage; Integrator (pembaca 11 berkas BPS/WDI, _berkas_raw/_sha256_raw, src/gold/nasional.py, integrasi main) | Terisi (4 entri) |

## Log Pemakaian AI

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| - | 124450033 — Afghanis Nursholehatunnisa | Belum diisi oleh anggota | Komponen Transformasi dan panel (src/gold/panel.py, aturan snapshot, rincian, periode, dan sel kosong grid K-012 s.d. K-015) | Belum diisi — wajib diisi sendiri oleh 124450033 sebelum 6 Des 23.59 WIB (cantumkan alat AI yang dipakai beserta perubahannya, atau nyatakan secara jujur jika tidak memakai AI) |
| - | 124450039 — Najwa Putri Yopu | Belum diisi oleh anggota | Komponen Validasi dan dokumentasi (src/validasi/, 19 aturan pemeriksaan Silver & Gold, laporan validasi) | Belum diisi — wajib diisi sendiri oleh 124450039 sebelum 6 Des 23.59 WIB (cantumkan alat AI yang dipakai beserta perubahannya, atau nyatakan secara jujur jika tidak memakai AI) |
| - | 124450042 — Helmy Surya Pratama | Belum diisi oleh anggota | Komponen Profil dan pembersihan (K-001 s.d. K-011, K-016, deteksi IQR/patahan seri 2008, grid per seri, serta uji reproduksi) | Belum diisi — wajib diisi sendiri oleh 124450042 sebelum 6 Des 23.59 WIB (cantumkan alat AI yang dipakai beserta perubahannya, atau nyatakan secara jujur jika tidak memakai AI) |
| 2026-11-22 | 124450067 — Ghiyats Thabularasa M | Gemini | Merancang skema DDL relasional Silver & seri (src/gold/silver.sql), loader DuckDB (src/gold/muat_sql.py), serta identifikasi pasangan irisan var192 vs SI.POV.NAHC (K-013, K-014) | Menambahkan konstrain PRIMARY KEY komposit dan CHECK domain nilai/wilayah, menetapkan acuan Semester 1 (Maret) tanpa merata-ratakan S1-S2, dan memverifikasi kecocokan jumlah baris DuckDB (3.897 baris) dengan silver.parquet |
| 2026-11-29 | 124450067 — Ghiyats Thabularasa M | Gemini | Memperluas DDL SQL untuk tabel Gold (panel, tabel_nasional, rekonsiliasi_nasional) dan menyempurnakan fungsi _buat_rekonsiliasi (src/gold/__init__.py) pada Kartu #24 dan #25 | Menambahkan pemetaan eksplisit periode YYYY-S1 BPS ke tahunan WDI (19 pasangan, selisih_median = -0,01 pp), menambahkan rekonsiliasi agregat SUM 33 provinsi untuk seri desa var2190 & var2191 (selisih = 0), serta mengecualikan berkas biner *.duckdb dari Git |
| 2026-12-04 | 124450067 — Ghiyats Thabularasa M | Gemini | Menyusun catatan Sprint 1-2 (sprint/sprint-1/124450067.md, sprint/sprint-2/124450067.md), laporan individu (reports/individu/124450067.md), dan analisis pilihan basis data DuckDB vs JSON mentah di reports/tim.md | Menarik seluruh angka bukti langsung dari data/gold/gudang.duckdb (silver=3.897, panel=1.482, tabel_nasional=67, rekonsiliasi_nasional=48) dan results/124450067/metrics.json, serta menghapus duplikasi penulisan penjelasan di laporan |
| - | 124450123 — Manuel Frederika | Belum diisi oleh anggota | Komponen Ekstraksi dan lineage (pembaca berkas mentah BPS/WDI, penyematan _berkas_raw/_sha256_raw, dan pemetaan kode wilayah K-016) | Belum diisi — wajib diisi sendiri oleh 124450123 sebelum 6 Des 23.59 WIB (cantumkan alat AI yang dipakai beserta perubahannya, atau nyatakan secara jujur jika tidak memakai AI) |
| 2026-11-12 | 124450131 — Dafa Elpriza | Gemini | Merancang pembaca JSON/CSV BPS (src/ekstraksi/bps.py) & WDI (src/ekstraksi/wdi.py) dengan kolom lineage serta perbaikan pemanggilan CLI src.common.hasil | Mengubah pemotongan kunci datacontent BPS menjadi pencocokan dinamis berbasis kamus ID dimensi agar 0 kunci tak terbaca, memisahkan 74 entri metadata dari 7.804 baris observasi, dan memperbaiki urutan argumen posisional NIM pada CLI metrics.json |
| 2026-11-28 | 124450131 — Dafa Elpriza | Gemini | Menyusun modul tabel nasional Gold (src/gold/nasional.py) pada Sprint 2 untuk menyandingkan seri utama BPS dengan pembanding WDI per periode | Menambahkan kolom asal_angka dan aturan_agregasi, memastikan baris resmi Indonesia (wilayah_kode=9999) tidak diagregasi ulang dari provinsi, serta mengintegrasikan pembuatan tabel_nasional.parquet (67 baris) ke pipeline.py |
| 2026-12-05 | 124450131 — Dafa Elpriza | Gemini | Sprint 3 (Kartu #39): melengkapi bagian Validasi dan Reproduksibilitas serta Pembagian Kerja di reports/tim.md, meringkas reports/individu/124450131.md sesuai 5 bagian TEMPLATE.md, dan menyusun AI_LOG.md | Menarik seluruh angka tabel validasi (19/19 lolos) dan keluaran Silver/Gold langsung dari data/silver/, data/gold/, dan reports/validasi.md, memangkas laporan individu menjadi di bawah batas 1.200 kata di luar tabel/kode, serta menuliskan 4 keterbatasan proyek secara jujur |

