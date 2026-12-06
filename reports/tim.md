# Laporan Tim — Tim Cakrawal (Kelompok 15) — Kasus 15: Kemiskinan di Daerah Tertinggal

## Ringkasan

Tim Cakrawal mengerjakan **Kasus 15: Kemiskinan di Daerah Tertinggal** (Klaster D — Kemiskinan dan Ketimpangan, Tujuan SDG `10` dan indikator kemiskinan nasional SDG `1.2.1`) dengan mengolah tiga seri utama tingkat provinsi dari Badan Pusat Statistik (BPS) — `var192` (*Persentase Penduduk Miskin Menurut Provinsi dan Daerah*, `persen`, `2007` s.d. `2026-S1`), `var2190` (*Jumlah Desa Mandiri Menurut Provinsi*, `desa`, `2019`–`2021`), dan `var2191` (*Jumlah Desa Tertinggal Menurut Provinsi*, `desa`, `2019`–`2021`) — serta satu seri pembanding nasional dari World Development Indicators (WDI) yaitu `SI.POV.NAHC` (*Poverty headcount ratio at national poverty lines*, `persen`, `1996`–`2025`).

**Temuan utama kualitas data:** Seluruh `3.897` observasi pada lapisan Silver bersih dari duplikasi maupun kesalahan aritmetika penjumlahan rincian desa, namun kualitas kelengkapan panel Gold sangat dipengaruhi oleh kesenjangan struktural — pemekaran wilayah (Kalimantan Utara `< 2015` dan 4 DOB Papua `< 2024`), absennya wilayah administrasi desa di DKI Jakarta, `38` baris kosong non-survei pada WDI, serta indikasi patahan seri serentak tahun `2008` pada `var192` — yang seluruhnya dipertahankan dan ditandai secara eksplisit tanpa imputasi atau interpolasi (`K-001` s.d. `K-016`).

## Data dan Lineage

### 1. Sumber, Format Mentah, dan Jumlah Berkas

Paket data Kasus 15 berasal dari satu *snapshot* tanggal `2026-10-20` dan memuat **11 berkas mentah** di `data/raw/` (`7` berkas observasi = **7.804 baris mentah**, `4` berkas metadata = **74 entri**):

| Sumber | Format | Jumlah Berkas | Isi | Jumlah Baris / Entri | Peran di Pipeline |
|---|---|---:|---|---:|---|
| BPS (`var192`, `var2190`, `var2191`) | JSON | 3 | `3.461` (`var192`) + `102` (`var2190`) + `306` (`var2191`) | 3.869 baris | Sumber utama pembentukan baris BPS di Silver |
| BPS (`var192`, `var2190`, `var2191`) | CSV | 3 | `3.461` (`var192`) + `102` (`var2190`) + `306` (`var2191`) | 3.869 baris | Diekstrak & diverifikasi silang; tidak digandakan ke Silver (`K-014`) |
| BPS (`manifest_asal.json`) | JSON | 1 | Metadata judul, satuan, dan tanggal rilis tabel BPS | 1 entri | Verifikasi judul & satuan katalog seri (`src/silver/metadata.py`) |
| WDI (`kelompok-06-hal-01.json`) | JSON | 1 | `66` baris `SI.POV.NAHC` (`28` terisi, `38` null `1960`–`2025`) | 66 baris | Sumber pembanding nasional di Silver (`28` baris bernilai) & Gold |
| WDI (`sumber.json`, `sumber2_indikator.json`, `sumber46_indikator.json`) | JSON | 3 | Daftar sumber (`71`) + metadata indikator (`2` entri `SI.POV.NAHC`) | 73 entri | Verifikasi definisi & penetapan satuan `persen` (`K-002`) |
| **Total Paket Kasus 15** | | **11** | | **7.804 obs. + 74 meta** | **11/11 cocok dengan `data/raw/MANIFEST.csv`** |

### 2. Pembentukan `_berkas_raw` dan `_sha256_raw`

Setiap baris observasi yang dibaca oleh `src/ekstraksi/bps.py` dan `src/ekstraksi/wdi.py` langsung disematkan dua kolom keterlacakan (*lineage*) sebelum digabungkan ke `data/silver/silver.parquet`:
1. **`_berkas_raw`**: diisi dengan jalur berkas relatif terhadap `data/raw/` (contoh: `bps/2026-10-20/json/sdg10_10_1_1_f_v192.json` atau `wdi/2026-10-20/data/kelompok-06-hal-01.json`).
2. **`_sha256_raw`**: dihitung langsung secara programatik dari berkas mentah menggunakan fungsi `sha256_raw()` pada `src/common/manifest.py` (tidak ditulis manual) dan diverifikasi otomatis terhadap `data/raw/MANIFEST.csv` saat `python pipeline.py` maupun `python -m src.common.skema data/silver/silver.parquet` dijalankan.

Dengan demikian, `data/silver/silver.parquet` memuat **3.897 baris** (`3.461` `var192` + `102` `var2190` + `306` `var2191` + `28` `SI.POV.NAHC`) yang berasal dari **4 berkas sumber** dan mencakup **39 kode wilayah** (`38` provinsi + `9999` Indonesia).

### 3. Pilihan Penyimpanan Basis Data (DuckDB) vs Dokumen JSON Mentah

Pada lapisan *Bronze/Raw*, berkas mentah BPS dan WDI dipertahankan sebagai dokumen JSON asli agar struktur bersarang (*nested*) seperti `datacontent` BPS dan metadata WDI terjaga utuh sebagai arsip sumber. Pada lapisan terkurasi (*Silver* dan *Gold*), tim memilih basis data kolumnar relasional **DuckDB** (`data/gold/gudang.duckdb`) dengan skema DDL berkunci primer (`PRIMARY KEY`) serta batasan domain (`CHECK`) di `src/gold/silver.sql`, karena:
- Penegakan integritas entitas dan tipe data ketat (`schema-on-write`) langsung saat pemuatan data tanpa memerlukan server basis data terpisah (*zero-config*).
- Mendukung kueri analitik lintas provinsi dan lintas seri secara cepat serta terverifikasi identik jumlah barisnya dengan berkas Parquet (`silver=3.897`, `panel=1.482`, `tabel_nasional=67`, `rekonsiliasi_nasional=48`).
- Berkas biner `data/gold/gudang.duckdb` dikecualikan dari Git (`.gitignore`) dan dibangun ulang deterministik oleh `python pipeline.py`; `data/gold/gold.sqlite` masih dipertahankan untuk kompatibilitas tabel panel awal.

## Masalah Data dan Penanganannya

Seluruh keputusan penanganan masalah data dicatat dalam `log-keputusan.csv` (`K-001` s.d. `K-016` serta koreksi kode wilayah `124450123`) tanpa menghapus observasi valid atau mengarang angka pengisi celah:

| Kategori Masalah | Seri Terdampak | Jumlah Baris / Sel Terdampak | Keputusan Penanganan | Alternatif yang Ditolak | ID Log |
|---|---|---|---|---|---|
| **Missing / Celah Panel** | `SI.POV.NAHC`, `var192`, `var2190`, `var2191` | **38** dari `66` baris WDI bernilai null (`1960`–`1995`, `1997`–`1998`); **153** sel kosong pada grid `panel.parquet` (`139` `belum_ada`, `8` `batas_lama`, `6` `tidak_diterbitkan`); pada panel per seri: **31** sel `kosong` + **123** `belum_terbit` per rincian di `panel_var192` dan **3** `kosong` + **12** `belum_terbit` per rincian di `panel_var2190`/`panel_var2191` | Baris tanpa nilai tidak dimasukkan ke Silver; celah grid Gold dipertahankan `NaN` tanpa imputasi/interpolasi dan diberi penanda `status_sel` (`terisi`, `kosong`, `belum_terbit`, `belum_ada`, `batas_lama`, `tidak_diterbitkan`) | Menginterpolasi nilai `1997`–`1998` WDI atau membuang sel kosong dari grid panel Gold | `K-003`, `K-015`, `K-016` |
| **Outlier & Nilai Nol** | `var192`, `var2190`, `var2191` | **299** penandaan calon anomali IQR pada `var192` (`106` Jumlah, `106` Perdesaan, `87` Perkotaan; **68** sel `outlier` di `panel.parquet`); **68** baris bernilai `0` di Silver (`2` `var192` DKI Jakarta Perdesaan, `15` `var2190`, `51` `var2191`) | Mempertahankan seluruh nilai tinggi Papua/Papua Barat dan nilai `0` tanpa koreksi; membawa label `outlier` ke kolom `penanda` di Gold | Menghapus atau mengubah nilai ekstrem maupun nilai nol menjadi missing berdasarkan ambang statistik saja | `K-009`, `K-011`, `K-015` |
| **Patahan Seri (*Series Break*)** | `var192`, `var2190`, `var2191` | **98** sel `var192` tahun `2008` (`33` provinsi Jumlah, `33` Perkotaan, `32` Perdesaan); **165** sel berlabel `patahan_seri` di `panel.parquet` (`33` `var192` 2008 + `66` `var2190` 2020–2021 + `66` `var2191` 2020–2021) dan **3** sel `patahan_wilayah` (pemekaran `2024-S1`) | Menandai titik patahan pada kolom `penanda` (`panel.parquet`) dan `penanda_patahan` (`panel_var192.parquet`) tanpa mengubah angka | Mengoreksi nilai `2008` atau menganggap penurunan serentak sebagai galat input | `K-006`, `K-015`, `K-016` |
| **Duplikasi & Snapshot** | Semua seri (`4` berkas Silver) | **0** baris duplikat pada kunci unik Silver (`reports/log-keputusan.csv`); **3.869** baris CSV BPS tidak digabung ulang agar tidak menggandakan **3.869** baris JSON BPS; `1` snapshot BPS (`2026-10-20`) | Deduplikasi memakai kunci komposit `6` kolom `(sumber, seri_kode, wilayah_kode, periode, rincian, _berkas_raw)`; jika ada multisnapshot dipilih terbaru menurut `URUTAN_BERKAS` (JSON WebAPI lebih dahulu daripada CSV) | Menghapus duplikasi tanpa membandingkan asal berkas/snapshot atau menggabungkan CSV & JSON ke Silver | `K-008`, `K-010`, `K-012`, `K-014` |
| **Format Periode, Satuan, & Rincian** | `var192`, `var2190`, `var2191`, `SI.POV.NAHC` | **3.897** baris Silver diseragamkan: **4** seri dikoreksi satuan/kode SDG (`SI.POV.NAHC` ditetapkan `persen`; `var2190`/`var2191` ditetapkan `desa`); **2.429** baris provinsi non-utama (`Perkotaan`, `Perdesaan`, `sangat_tertinggal`, `tertinggal`) tetap di Silver untuk `panel_var*` dan dipisah dari deret utama `panel.parquet` | Tahun disimpan `AAAA` (`tahun`), semester disimpan `AAAA-S1`/`AAAA-S2` (`semester`) tanpa dirata-ratakan; `panel_var192` menjaga seluruh rincian kemiskinan sementara `panel.parquet` menjaga satu deret utama per sel | Merata-ratakan `S1` (Maret) dan `S2` (September) menjadi angka tahunan atau membiarkan satuan `tidak_ada` | `K-002`, `K-013`, `K-014`, `K-016` |
| **Wilayah (38 Provinsi 2025)** | Semua seri | **39** kode wilayah baku di Silver (`38` provinsi kode 4 digit `1100`–`9700` + `9999` Indonesia); **0** kesalahan pemetaan | Memetakan wilayah berdasarkan kode BPS 4 digit (`1100` = Aceh, `9999` = Indonesia) sesuai susunan 38 provinsi 2025; pemekaran Kaltara (`2015`) dan 4 DOB Papua (`2024`) tidak dipecah mundur | Mencocokkan berdasarkan teks nama provinsi (ejaan tidak seragam) atau mengalikan kode 4 digit dengan `100` menjadi 6 digit | `K-001`, `K-016` (`124450123`) |
| **Konsistensi Aritmetika** | `var2191` | **102** kelompok wilayah-tahun (`33` provinsi + `1` Indonesia × `3` tahun = `102` pasangan; `306` baris) | Memverifikasi `Desa Sangat Tertinggal + Desa Tertinggal == Jumlah`; seluruh `102` kelompok berselisih `0` sehingga semua nilai dipertahankan | Mengubah atau menghapus nilai nol/ekstrem pada `var2191` | `K-007` |

## Integrasi dan Rekonsiliasi

Bagian ini mendokumentasikan hasil integrasi dan rekonsiliasi lintas sumber pada lapisan Gold (`data/gold/rekonsiliasi_nasional.parquet`, `data/gold/tabel_nasional.parquet`, `data/gold/gudang.duckdb`, `data/gold/panel_var2190.parquet`, dan `data/gold/panel_var2191.parquet`) beserta aturan yang tercatat di `log-keputusan.csv`. Seluruh selisih dijelaskan dan **tidak dihapus** ataupun diisi secara sintetis.

### 1. Pasangan yang Dibandingkan

Tabel `data/gold/rekonsiliasi_nasional.parquet` (**48 baris**, `12` kolom) mendefinisikan tiga pasangan rekonsiliasi nasional:

| ID Pasangan | Seri Utama (Kiri) | Seri Pembanding (Kanan) | Cakupan & Satuan | Jumlah Baris | Dapat Dibandingkan | Kategori Penjelasan Dominan |
|---|---|---|---:|---:|---:|---|
| **`P1_var192_vs_WDI`** | BPS `var192` (Indonesia `9999`, rincian `Jumlah`) | WDI `SI.POV.NAHC` (`Total`, Indonesia) | Nasional, `persen` | 42 | **19** (`2007`–`2011`, `2012-S1` s.d. `2025-S1`) | `metode berbeda` (`19` baris); `23` baris `Tidak dapat dibandingkan` |
| **`P2_var2190_desa_tertinggal`** | `var2190_agregat_provinsi` (`SUM` 33 provinsi aktif Gold) | `var2190_bps_indonesia` (baris `INDONESIA` di BPS) | Nasional, `desa` (`2019`–`2021`) | 3 | **3** (`2019`, `2020`, `2021`) | `cakupan berbeda` (verifikasi agregat 33 provinsi = baris `INDONESIA`) |
| **`P3_var2191_jumlah_desa`** | `var2191_agregat_provinsi` (`SUM` 33 provinsi aktif Gold, rincian `Jumlah`) | `var2191_bps_indonesia` (baris `INDONESIA` di BPS) | Nasional, `desa` (`2019`–`2021`) | 3 | **3** (`2019`, `2020`, `2021`) | `cakupan berbeda` (verifikasi agregat 33 provinsi = baris `INDONESIA`) |
| **Total** | | | | **48** | **25** | **23 tidak dapat dibandingkan** |

Selain itu, perbandingan kontekstual antarseri desa (`P2` pada `reports/pasangan-rekonsiliasi.md`) membandingkan `var2191` (`Jumlah` desa tertinggal + sangat tertinggal) terhadap `var2190` (desa mandiri) pada periode irisan `2019`–`2021` (`3` tahun) tanpa baris Indonesia.

### 2. Besar Selisih pada Tabel Rekonsiliasi

#### A. Pasangan `P1_var192_vs_WDI` (`2007`–`2025`, 19 Tahun Irisan)

Pada `rekonsiliasi_nasional.parquet` dan `tabel_nasional.parquet` (**67 baris**), WDI `SI.POV.NAHC` dipadankan dengan angka BPS Tahunan (`2007`–`2011`) serta BPS **Semester 1 / Maret** (`2012-S1` s.d. `2025-S1`, karena BPS tidak menerbitkan angka tahunan tunggal mulai `2012`):

| Periode BPS (`P1`) | BPS `var192` (%) | WDI `SI.POV.NAHC` (%) | Selisih `BPS − WDI` (pp) | BPS `S2` (September, %) | Selisih `S2 − WDI` (pp) | Status di `rekonsiliasi_nasional.parquet` |
|---|---:|---:|---:|---:|---:|---|
| `2007` | 16,58 | 16,6 | -0,02 | — | — | Dapat dibandingkan (`metode berbeda`) |
| `2008` | 15,42 | 15,4 | +0,02 | — | — | Dapat dibandingkan (`metode berbeda`) |
| `2009` | 14,15 | 14,2 | -0,05 | — | — | Dapat dibandingkan (`metode berbeda`) |
| `2010` | 13,33 | 13,3 | +0,03 | — | — | Dapat dibandingkan (`metode berbeda`) |
| `2011` | 12,49 | 12,5 | -0,01 | — | — | Dapat dibandingkan (`metode berbeda`) |
| `2012-S1` | 11,96 | 12,0 | -0,04 | 11,66 | -0,34 | Dapat dibandingkan (`metode berbeda`) |
| `2013-S1` | 11,37 | 11,4 | -0,03 | 11,47 | +0,07 | Dapat dibandingkan (`metode berbeda`) |
| `2014-S1` | 11,25 | 11,3 | -0,05 | 10,96 | -0,34 | Dapat dibandingkan (`metode berbeda`) |
| `2015-S1` | 11,22 | 11,2 | +0,02 | 11,13 | -0,07 | Dapat dibandingkan (`metode berbeda`) |
| `2016-S1` | 10,86 | 10,9 | -0,04 | 10,70 | -0,20 | Dapat dibandingkan (`metode berbeda`) |
| `2017-S1` | 10,64 | 10,6 | +0,04 | 10,12 | -0,48 | Dapat dibandingkan (`metode berbeda`) |
| `2018-S1` | 9,82 | 9,8 | +0,02 | 9,66 | -0,14 | Dapat dibandingkan (`metode berbeda`) |
| `2019-S1` | 9,41 | 9,4 | +0,01 | 9,22 | -0,18 | Dapat dibandingkan (`metode berbeda`) |
| `2020-S1` | 9,78 | 9,8 | -0,02 | 10,19 | +0,39 | Dapat dibandingkan (`metode berbeda`) |
| `2021-S1` | 10,14 | 10,1 | +0,04 | 9,71 | -0,39 | Dapat dibandingkan (`metode berbeda`) |
| `2022-S1` | 9,54 | 9,5 | +0,04 | 9,57 | +0,07 | Dapat dibandingkan (`metode berbeda`) |
| `2023-S1` | 9,36 | 9,4 | -0,04 | — | — | Dapat dibandingkan (`metode berbeda`) |
| `2024-S1` | 9,03 | 9,0 | +0,03 | 8,57 | -0,43 | Dapat dibandingkan (`metode berbeda`) |
| `2025-S1` | 8,47 | 8,5 | -0,03 | 8,25 | -0,25 | Dapat dibandingkan (`metode berbeda`) |

- **Ringkasan `P1` (`19` pasangan):** Seluruh selisih `BPS − WDI` berada pada rentang **-0,05 s.d. +0,04 pp** (median **-0,01 pp**, rata-rata absolut **0,031 pp**; khusus `14` tahun `2012-S1`–`2025-S1` rata-rata absolut **0,032 pp**). Sebaliknya, pembandingan terhadap `S2` (`13` baris `2012-S2`–`2025-S2` tanpa `2023-S2`) berselisih jauh lebih besar hingga **-0,48 pp** (`2017-S2`, rata-rata absolut **0,258 pp**). Ini membuktikan bahwa WDI `SI.POV.NAHC` mengambil angka **Semester 1 (Maret)** BPS sebagai seri tahunan Indonesia mulai `2012`.
- **23 baris `Tidak dapat dibandingkan` pada `P1`:** `9` baris pra-2007 (`1996`, `1999`–`2006`) hanya tersedia di WDI (`16,0%`–`23,4%`), `13` baris `2012-S2`–`2025-S2` hanya tersedia di BPS (`8,25%`–`11,66%`, `2023-S2` tidak terbit), dan `1` baris `2026-S1` (`8,07%`) hanya tersedia di BPS (`K-005`).

#### B. Pasangan Seri Desa (`P2_var2190_desa_tertinggal` & `P3_var2191_jumlah_desa`, `2019`–`2021`)

| Pasangan & Rincian | Tahun | Agregat 33 Provinsi (Gold) | Baris `INDONESIA` (`9999`, BPS) | Selisih (Gold − BPS) | Selisih Kontekstual (`var2191 − var2190`) | Status |
|---|---:|---:|---:|---:|---:|---|
| `P2` — `var2190` (Desa Mandiri) | 2019 | 1.444 | 1.444 | **0** | — | Dapat dibandingkan (`cakupan berbeda`) |
| `P2` — `var2190` (Desa Mandiri) | 2020 | 2.310 | 2.310 | **0** | — | Dapat dibandingkan (`cakupan berbeda`) |
| `P2` — `var2190` (Desa Mandiri) | 2021 | 2.906 | 2.906 | **0** | — | Dapat dibandingkan (`cakupan berbeda`) |
| `P3` — `var2191` (`Jumlah`: Sangat Tertinggal + Tertinggal) | 2019 | 19.152 | 19.152 | **0** | 17.708 | Dapat dibandingkan (`cakupan berbeda`) |
| `P3` — `var2191` (`Jumlah`: Sangat Tertinggal + Tertinggal) | 2020 | 15.246 | 15.246 | **0** | 12.936 | Dapat dibandingkan (`cakupan berbeda`) |
| `P3` — `var2191` (`Jumlah`: Sangat Tertinggal + Tertinggal) | 2021 | 13.215 | 13.215 | **0** | 10.309 | Dapat dibandingkan (`cakupan berbeda`) |

*(Pada `panel_var2191.parquet`, subrincian `Desa Sangat Tertinggal` (`6.180`, `5.469`, `5.061`) dan `Desa Tertinggal` (`12.972`, `9.777`, `8.154`) juga menjumlah tepat ke baris `INDONESIA` dengan selisih `0` di ketiga tahun.)*

### 3. Penjelasan Setiap Kategori Selisih

1. **`metode` (`metode berbeda`):** Seluruh `19` selisih pada `P1_var192_vs_WDI` (`-0,05` s.d. `+0,04` pp) disebabkan oleh perbedaan presisi penyajian — BPS menerbitkan `2` angka di belakang koma, sedangkan WDI membulatkannya ke `1` angka di belakang koma — serta konvensi WDI memilih rilis Semester 1 (Maret) BPS sebagai angka tahunan sejak `2012`.
2. **`cakupan` (`cakupan berbeda`):** Pada `P2` dan `P3`, penjumlahan `33` provinsi aktif tepat sama dengan baris `INDONESIA` (`selisih = 0`), yang membuktikan agregat nasional BPS hanya menjumlahkan `33` provinsi aktif tanpa DKI Jakarta (tidak memiliki desa) dan `4` DOB Papua (belum dimekarkan pada `2019`–`2021`). Pada `P1`, perbedaan cakupan periode muncul di `23` baris `Tidak dapat dibandingkan` (`1996`, `1999`–`2006` hanya WDI; `2012-S2`–`2025-S2` & `2026-S1` hanya BPS), sedangkan rincian `Perkotaan`/`Perdesaan` tidak dipasangkan karena tidak ada di WDI (`K-004`).
3. **`definisi`:** `var192` dan `SI.POV.NAHC` mengukur definisi garis kemiskinan nasional yang sama (SDG `1.2.1`) sehingga selisih definisi pada `P1` adalah `0`. Perbedaan besar antara `var2191` (`19.152` → `13.215` desa) dan `var2190` (`1.444` → `2.906` desa) merupakan perbedaan definisi klasifikasi status desa, sedangkan perubahan kerangka desa Podes `2020` ke `2021` ditandai sebagai `patahan_seri` di `panel.parquet` (`K-015`).
4. **`vintage`:** Paket data BPS hanya memuat satu snapshot (`2026-10-20`), sehingga revisi antar-rilis BPS belum dapat diamati (`K-010`, `K-012`); keselarasan WDI dengan BPS hingga `2025-S1` (`8,47%` vs `8,5%`) menunjukkan tidak ada keterlambatan rilis (*vintage lag*) pada angka nasional tahun `2025`.
5. **`belum terjelaskan`:** **0 baris** pada `rekonsiliasi_nasional.parquet` masuk kategori `belum terjelaskan` — seluruh `25` pasangan yang dapat dibandingkan telah terjelaskan oleh pembulatan `1` desimal (`P1`) maupun kesesuaian agregasi 33 provinsi (`P2`, `P3`). *(Catatan: penurunan serentak `var192` tahun `2008` adalah patahan internal seri `var192` pada `K-006`, bukan selisih antar-sumber.)*

## Validasi dan Reproduksibilitas

### 1. Aturan Validasi dan Hasil (`src/validasi/`)

Validasi otomatis dijalankan setiap kali `python pipeline.py` dieksekusi (`reports/validasi.md`). Seluruh **19 aturan pemeriksaan** pada Silver dan Gold berstatus **LOLOS (0 gagal)**:

| Tahap | Aturan | Status | Hasil Aktual |
|---|---|---|---|
| Silver | `rentang_var2191` | LOLOS | `var2191`: `306` nilai diperiksa (`>= 0`). |
| Silver | `rentang_var2190` | LOLOS | `var2190`: `102` nilai diperiksa (`>= 0`). |
| Silver | `rentang_var192` | LOLOS | `var192`: `3.461` nilai diperiksa (`0`–`100` persen). |
| Silver | `rentang_SI.POV.NAHC` | LOLOS | `SI.POV.NAHC`: `28` nilai diperiksa (`0`–`100` persen). |
| Silver | `keunikan_kunci` | LOLOS | `0` baris duplikat pada kunci `(sumber, seri_kode, wilayah_kode, periode, rincian, _berkas_raw)`. |
| Silver | `konsistensi_satuan` | LOLOS | `0` satuan tidak sesuai (`persen` untuk `var192`/`SI.POV.NAHC`, `desa` untuk `var2190`/`var2191`). |
| Silver | `konsistensi_periode` | LOLOS | `0` format periode tidak sesuai (`AAAA` atau `AAAA-S1`/`AAAA-S2`). |
| Silver | `penjumlahan_rincian_desa` | LOLOS | `102` kelompok wilayah-tahun `var2191` diperiksa; `0` kelompok berselisih terhadap rincian `Jumlah`. |
| Gold | `kelengkapan_panel` | LOLOS | `panel_provinsi.parquet` memiliki `1.368` baris dan `17` kolom. |
| Gold | `keunikan_panel` | LOLOS | `0` baris duplikat pada kunci `(wilayah_kode, nama_wilayah, periode, jenis_periode)`. |
| Gold | `nilai_panel` | LOLOS | `7` kolom indikator panel provinsi lolos pemeriksaan domain numerik. |
| Gold | `kelengkapan_panel_panjang` | LOLOS | `panel.parquet` memiliki `1.482` baris (`1.329` terisi, `153` kosong grid). |
| Gold | `keunikan_panel_panjang` | LOLOS | `0` baris duplikat pada kunci `(indikator, rincian, wilayah_kode, periode)`. |
| Gold | `konsistensi_status_panel_panjang` | LOLOS | Seluruh status sel (`terisi`, `belum_ada`, `batas_lama`, `tidak_diterbitkan`) konsisten dengan ketersediaan nilai. |
| Gold | `kelengkapan_rekonsiliasi` | LOLOS | `rekonsiliasi_nasional.parquet` memiliki `48` baris (`3` pasangan aktif). |
| Gold | `konsistensi_selisih` | LOLOS | `25` pasangan nilai BPS dan WDI diperiksa dengan selisih konsisten. |
| Gold | `penanda_sel_panel_var192` | LOLOS | `panel_var192.parquet`: `1.254` baris (`38` provinsi × `33` periode) tanpa imputasi celah. |
| Gold | `penanda_sel_panel_var2190` | LOLOS | `panel_var2190.parquet`: `114` baris (`38` provinsi × `3` periode) tanpa imputasi celah. |
| Gold | `penanda_sel_panel_var2191` | LOLOS | `panel_var2191.parquet`: `114` baris (`38` provinsi × `3` periode) tanpa imputasi celah. |

Selain itu, pengujian unit dan integrasi (`python -m unittest discover -s tests`) meloloskan **9 dari 9 pengujian** dalam `0,352 s`, dan pemeriksaan skema starter (`python -m src.common.skema data/silver/silver.parquet`) berstatus **LOLOS** (`3,897 baris, 4 seri, 39 wilayah, 4 berkas sumber`).

### 2. Waktu Eksekusi `python pipeline.py` dari Nol

Pengujian reproduksi bersih (menghapus terlebih dahulu semua berkas di `data/silver/` dan `data/gold/` lalu menjalankan `python pipeline.py` pada lingkungan Python `.venv` Windows) mencatat total waktu proses **4,58 detik** (jauh di bawah batas `15 menit`), dengan rincian langkah internal:
- `ekstraksi`: **0,2 s** (`11/11` berkas cocok dengan `MANIFEST.csv`).
- `silver`: **0,1 s** (`3.897` baris tersimpan ke `data/silver/silver.parquet`).
- `gold`: **1,3 s** (`panel_provinsi.parquet` `1.368` baris, `rekonsiliasi_nasional.parquet` `48` baris, `panel_var192.parquet` `1.254` baris, `panel_var2190.parquet` `114` baris, `panel_var2191.parquet` `114` baris, `panel.parquet` `1.482` baris, `panel_lebar.parquet` `1.230` baris, `tabel_nasional.parquet` `67` baris, `gold.sqlite`, dan `gudang.duckdb` `5` tabel).
- `validasi`: **0,4 s** (`19/19` aturan `LOLOS`).

### 3. Perintah Reproduksi

```bash
git clone https://github.com/dafaelpriza/capstone-dw-kelompok-15.git && cd capstone-dw-kelompok-15
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 15
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

### 4. Keterbatasan yang Tersisa

1. **Snapshot BPS Tunggal:** Paket data hanya memuat satu *snapshot* BPS (`2026-10-20`), sehingga pelacakan revisi historis antar-*snapshot* BPS serta konfirmasi penyebab metodologis penurunan serentak `var192` tahun `2008` belum dapat dilakukan (`K-006`, `K-010`).
2. **Analisis Arsip WDI (`142` Rilis):** Penelusuran revisi historis `SI.POV.NAHC` lintas `142` rilis arsip WDI (Tahap 7) belum dikerjakan dalam repositori ini.
3. **Tolok Ukur Skala Pandas vs DuckDB/Dask:** Gudang relasional DuckDB (`data/gold/gudang.duckdb`) telah diterapkan dengan DDL berkunci primer, namun pengukuran tolok ukur waktu dan memori antara pandas vs DuckDB/Dask pada arsip WDI skala penuh belum dikerjakan.
4. **Duplikasi Penyimpanan SQLite & DuckDB:** Berkas `data/gold/gold.sqlite` masih dipertahankan untuk kompatibilitas skrip awal di samping `data/gold/gudang.duckdb`.
5. **Normalisasi Hitungan Desa (`var2190`/`var2191`):** Panel Gold menyimpan hitungan desa dalam satuan asli `desa`; data jumlah total desa per provinsi sebagai penyebut normalisasi belum diunduh dalam paket utama sehingga perbandingan antarprovinsi pada seri desa harus memperhitungkan luas/jumlah desa wilayah masing-masing.

## Pembagian Kerja

| Anggota | NIM | Komponen Utama | Tugas Sampingan | Bagian Laporan yang Ditulis |
|---|---|---|---|---|
| Dafa Elpriza | `124450131` | Ekstraksi dan Lineage | Integrator | *Ringkasan*, *Data dan Lineage* (ekstraksi 11 berkas & `tabel_nasional`), *Validasi dan Reproduksibilitas*, serta laporan individu `124450131.md` |
| Manuel Frederika | `124450039` | Ekstraksi dan Lineage | Penjaga Data dan Evaluasi | *Data dan Lineage* (verifikasi metadata `src/silver/metadata.py` & `docs/seri.csv`), serta laporan individu `124450039.md` |
| Helmy Surya Pratama | `124450033` | Profil dan Pembersihan | Reproduksi dan Demo | *Masalah Data dan Penanganannya* (persiapan Gold `src/gold/panel.py`, `src/wilayah.py`, aturan `K-012`–`K-015`), serta laporan individu `124450033.md` |
| Afghanis Nursholehatunnisa | `124450042` | Transformasi dan Panel | Analis Utama | *Masalah Data dan Penanganannya* (profil, outlier, patahan seri `K-001`–`K-011`, grid per seri `K-016`), *Integrasi dan Rekonsiliasi*, penyelarasan akhir `reports/tim.md`, serta laporan individu `124450042.md` |
| Ghiyats Thabularasa M | `124450067` | Integrasi, Penyimpanan, dan Skala | Koordinator | *Data dan Lineage* (pilihan DuckDB vs JSON mentah), *Integrasi dan Rekonsiliasi* (`rekonsiliasi_nasional.parquet` & `gudang.duckdb`), *Pembagian Kerja*, serta laporan individu `124450067.md` |
| Najwa Putri Yopu | `124450123` | Validasi dan Dokumentasi | Penjaga Data dan Evaluasi | *Validasi dan Reproduksibilitas* (19 aturan validasi, tes `tests/`, `docs/data-dictionary.md`, kode wilayah `124450123`), serta laporan individu `124450123.md` |
