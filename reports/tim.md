# Laporan Tim — Cakrawal, Kasus 15: Kemiskinan di Daerah Tertinggal

## Ringkasan

Tim Cakrawal merupakan Kelompok 15 pada Capstone Data Wrangling 2026 dengan topik **Kemiskinan di Daerah Tertinggal**. Kasus ini termasuk dalam Klaster D, yaitu Kemiskinan dan Ketimpangan, serta berkaitan dengan Sustainable Development Goal (SDG) 10, yaitu Reduced Inequalities.

Pengolahan data berfokus pada tiga seri utama dari Badan Pusat Statistik (BPS), yaitu `var192`, `var2190`, dan `var2191`, serta seri pembanding internasional dari World Development Indicators (WDI), yaitu `SI.POV.NAHC`.

Pada Sprint 1, tim telah melakukan identifikasi sumber data, pemeriksaan awal kualitas data, dan penetapan keputusan terkait pemetaan kode wilayah, satuan indikator, penanganan nilai kosong, serta pemilihan rincian yang sebanding antara BPS dan WDI. Pemeriksaan lanjutan juga dilakukan terhadap nilai nol, calon outlier, indikasi patahan seri, konsistensi kategori, dan aturan deduplikasi. Seluruh keputusan tersebut dicatat dalam `log-keputusan.csv` dengan kode K-001 sampai K-011.

Hasil pemeriksaan menunjukkan adanya indikasi penurunan serentak pada seri `var192` dari 2007 ke 2008, nilai kemiskinan tinggi di Papua dan Papua Barat, serta nilai nol pada beberapa seri. Namun, belum ditemukan bukti yang cukup untuk menetapkan temuan tersebut sebagai galat input. Oleh karena itu, nilai-nilai tersebut dipertahankan dan tidak dilakukan koreksi tanpa dasar yang jelas.

## Data dan Lineage

Data yang digunakan berasal dari BPS dan World Development Indicators (WDI). Paket data kasus Kelompok 15 menggunakan snapshot tanggal 20 Oktober 2026 dan terdiri atas 11 berkas mentah, dengan rincian sebagai berikut.

| Sumber | Jenis berkas | Jumlah |
|---|---|---:|
| BPS | CSV | 3 |
| BPS | JSON | 3 |
| BPS | `manifest_asal.json` | 1 |
| WDI | JSON | 4 |
| **Total** | | **11** |

Seri BPS yang digunakan meliputi:

- `var192`: Persentase Penduduk Miskin (P0) menurut provinsi dan daerah, dengan satuan persen serta ketersediaan periode 2007 sampai 2026-S1.
- `var2190`: Indikator jumlah desa mandiri dengan ketersediaan data 2019–2021.
- `var2191`: Indikator desa tertinggal berdasarkan kategori Desa Sangat Tertinggal, Desa Tertinggal, dan Jumlah, dengan ketersediaan data 2019–2021.

Seri pembanding WDI adalah `SI.POV.NAHC`, yaitu rasio penduduk miskin berdasarkan garis kemiskinan nasional.

Dalam proses pembentukan data Silver, kolom `_berkas_raw` digunakan untuk menyimpan lokasi berkas sumber, sedangkan `_sha256_raw` digunakan untuk menyimpan hash berkas berdasarkan manifest. Informasi tersebut diperlukan agar setiap baris data hasil pengolahan dapat ditelusuri kembali ke sumber mentahnya.

## Masalah Data dan Penanganannya

Berdasarkan hasil ekstraksi, integrasi, dan profiling data pada Sprint 1, ditemukan beberapa permasalahan yang perlu diperhatikan sebelum data digunakan untuk analisis lebih lanjut. Permasalahan tersebut meliputi celah panel, anomali, patahan seri, revisi data, konsistensi nilai, serta standardisasi katalog dan wilayah. Penanganan dilakukan dengan mempertahankan data yang belum terbukti salah dan mencatat setiap keputusan dalam `log-keputusan.csv`.

### 1. Celah Panel dan Missing Value

Pada indikator WDI `SI.POV.NAHC`, ditemukan **38 nilai kosong dari 66 baris data**. Nilai kosong tersebut tidak langsung dihapus atau diisi menggunakan interpolasi karena belum terdapat dasar yang cukup untuk memperkirakan nilai sebenarnya.

Penanganannya adalah:
- Nilai kosong tidak diinterpolasi, termasuk pada periode yang tidak memiliki data.
- Baris tanpa nilai tidak dimasukkan ke dalam data Silver.
- Kelengkapan data tetap dilaporkan melalui hasil profiling.
- Analisis integrasi hanya menggunakan periode yang memiliki data pada kedua sumber.

Berdasarkan keputusan K-003 dan K-005, periode yang dapat dibandingkan antara BPS dan WDI adalah **2007–2025 (19 tahun)**. Data tahun 2026 hanya tersedia pada BPS sehingga tidak digunakan dalam perbandingan kedua sumber.

### 2. Anomali dan Outlier

Hasil deteksi anomali menggunakan metode Interquartile Range (IQR) menghasilkan calon anomali pada variabel `var192` sebagai berikut:

| Seri | Jumlah calon anomali |
|---|---:|
| Jumlah | 106 |
| Perdesaan | 106 |
| Perkotaan | 87 |
| **Total penandaan** | **299** |

Angka tersebut merupakan jumlah penandaan pada masing-masing seri, bukan jumlah observasi unik. Hasil IQR digunakan sebagai alat identifikasi awal dan tidak otomatis menunjukkan kesalahan input.

Beberapa nilai tinggi pada wilayah Papua dan Papua Barat muncul secara berurutan pada beberapa periode. Berdasarkan keputusan K-009, nilai tersebut dipertahankan sebagai calon outlier yang mungkin mencerminkan kondisi sebenarnya karena belum ditemukan bukti kesalahan input.

Nilai nol pada `var192`, `var2190`, dan `var2191` juga dipertahankan sesuai keputusan K-011. Nilai nol tidak diubah menjadi missing value maupun dihapus karena belum terbukti sebagai kesalahan pencatatan.

Dengan demikian, calon anomali tetap ditandai dan didokumentasikan, tetapi tidak langsung dikoreksi atau dihapus.

### 3. Patahan Seri (Series Break)

Pada variabel `var192`, ditemukan penurunan nilai secara serentak pada tahun 2008 di berbagai provinsi. Pola tersebut terlihat pada:
- **33 provinsi** untuk seri Jumlah.
- **33 provinsi** untuk seri Perkotaan.
- **32 provinsi** untuk seri Perdesaan.

Pola penurunan yang terjadi secara bersamaan mengindikasikan kemungkinan adanya patahan seri, misalnya akibat perubahan definisi, metode pengukuran, atau proses pengumpulan data.

Berdasarkan keputusan K-006, nilai tahun 2008 tetap dipertahankan dan ditandai sebagai potensi patahan seri. Nilai tersebut tidak dikoreksi karena belum ditemukan bukti yang cukup untuk memastikan adanya perubahan metode atau definisi.

### 4. Duplikasi dan Revisi Data

Dalam pengelolaan data, perlu dibedakan antara pengulangan observasi dari snapshot yang berbeda dan perubahan nilai pada observasi yang sama.

Berdasarkan keputusan K-008:
- Observasi diidentifikasi berdasarkan kombinasi seri, wilayah, detail, tahun, dan periode.
- Nilai yang sama dari snapshot berbeda diperlakukan sebagai pengulangan observasi, bukan duplikasi yang salah.
- Jika kombinasi identitas observasi yang sama memiliki nilai berbeda pada snapshot berbeda, perubahan tersebut dicatat sebagai indikasi revisi dan riwayat nilainya dipertahankan.
- Nilai dan asal snapshot tetap disimpan sebagai informasi pembanding untuk menelusuri perubahan data.

Berdasarkan keputusan K-010, pemeriksaan revisi antar-snapshot BPS belum dapat dilakukan karena data mentah yang tersedia hanya berasal dari satu snapshot, yaitu 20 Oktober 2026. Folder JSON merupakan bagian dari snapshot yang sama sehingga tidak dapat digunakan sebagai snapshot pembanding independen. Oleh karena itu, belum dapat disimpulkan bahwa tidak terdapat revisi data. Perbedaan nilai yang ditemukan tetap perlu ditelusuri berdasarkan identitas observasi dan asal snapshot sebelum ditetapkan sebagai revisi.

Oleh karena itu, belum dapat disimpulkan bahwa tidak terdapat revisi data. Perbedaan nilai yang ditemukan tetap perlu ditelusuri berdasarkan dimensi dan asal datanya sebelum ditetapkan sebagai revisi.

### 5. Validasi Konsistensi Data

Pada variabel `var2191`, dilakukan pemeriksaan hubungan aritmetika antara jumlah desa sangat tertinggal, desa tertinggal, dan total desa.

Hasil pemeriksaan menunjukkan bahwa pada **102 pasangan wilayah-periode**, penjumlahan kategori desa sangat tertinggal dan desa tertinggal sesuai dengan nilai total. Seluruh pasangan menghasilkan selisih sebesar nol.

Berdasarkan keputusan K-007, seluruh nilai dipertahankan karena telah memenuhi pemeriksaan konsistensi aritmetika. Nilai ekstrem maupun nol tidak diubah tanpa bukti kesalahan input.

### 6. Koreksi Katalog dan Standardisasi Wilayah

Standardisasi wilayah dilakukan untuk mengatasi ketidakkonsistenan penamaan wilayah dan memastikan proses integrasi menggunakan identitas wilayah yang seragam.

Berdasarkan keputusan K-001:
- Referensi wilayah menggunakan **38 provinsi** sesuai standar kode wilayah BPS tahun 2025.
- Kode `9999` digunakan untuk wilayah Indonesia.
- Kode provinsi menggunakan kode BPS dua digit yang dikalikan 100.
- Pencocokan wilayah dilakukan berdasarkan kode, bukan hanya nama wilayah.

Pada `var192` terdapat **39 kode wilayah**, yang terdiri atas 38 provinsi dan 1 agregat Indonesia.

Selain standardisasi wilayah, dilakukan koreksi metadata indikator WDI `SI.POV.NAHC` berdasarkan keputusan K-002. Satuan indikator ditetapkan sebagai persentase penduduk karena informasi tersebut sesuai dengan nama seri dan keterangan sumber (`sourceNote`), meskipun metadata awal tidak mencantumkan satuan secara jelas.

### 7. Ringkasan Hasil Profil Data

Hasil analisis profil Sprint 1 menunjukkan:

- Total observasi yang dianalisis: **3.869 baris**.
- Jumlah wilayah: **39 wilayah**.
- `var192` Jumlah: **1.164 observasi**.
- `var192` Perdesaan: **1.133 observasi**.
- `var192` Perkotaan: **1.164 observasi**.
- `var2190` Tidak ada: **102 observasi**.
- `var2191` Desa Sangat Tertinggal: **102 observasi**.
- `var2191` Desa Tertinggal: **102 observasi**.
- `var2191` Jumlah: **102 observasi**.

Dengan demikian, `var2191` memiliki 306 observasi secara keseluruhan dari tiga kategori, sedangkan `var2190` memiliki 102 observasi.

### Kesimpulan

Secara keseluruhan, Sprint 1 menemukan beberapa permasalahan data, yaitu missing value, calon outlier, potensi patahan seri, serta ketidakkonsistenan katalog wilayah dan metadata. Penanganan dilakukan dengan prinsip mempertahankan data selama belum terdapat bukti kuat bahwa nilai tersebut merupakan kesalahan input.

Selain itu, tim telah menetapkan aturan identifikasi duplikasi dan revisi data serta mempertahankan informasi yang diperlukan untuk menelusuri perubahan nilai. Namun, revisi antar-snapshot BPS belum dapat diverifikasi karena data yang tersedia hanya berasal dari satu snapshot.

Setiap keputusan dicatat dalam `log-keputusan.csv`, sedangkan hasil profiling dan deteksi calon anomali disimpan dalam berkas laporan. Pendekatan ini menjaga keterlacakan data serta memastikan bahwa perubahan pada tahap berikutnya dapat dipertanggungjawabkan.

### Pilihan Penyimpanan Basis Data (DuckDB) vs Dokumen JSON Mentah

Pada lapisan *Bronze/Raw*, respons mentah BPS dan WDI dipertahankan dalam format dokumen JSON asli agar seluruh struktur bersarang (*nested*) dan metadata sumber terjaga utuh tanpa risiko kehilangan atribut saat ekstraksi awal. Sebaliknya, pada lapisan *Silver* dan *Gold* (`panel`, `tabel_nasional`, dan `rekonsiliasi_nasional`), tim menggunakan basis data kolumnar relasional **DuckDB** (`data/gold/gudang.duckdb`) yang didefinisikan melalui skema DDL berkunci primer (`PRIMARY KEY`) serta batasan tipe dan rentang nilai (`CHECK`) pada `src/gold/silver.sql`.

Pendekatan relasional ber-skema cocok untuk lapisan terkurasi karena menjamin integritas entitas (mencegah duplikasi kombinasi wilayah × periode × indikator), memastikan konsistensi tipe numerik sebelum analisis, serta mempercepat kueri analitik dan rekonsiliasi lintas-tabel secara lokal tanpa memerlukan server basis data terpisah. Berkas biner `data/gold/gudang.duckdb` dikecualikan dari repositori Git melalui `.gitignore` dan dibentuk ulang secara deterministik setiap kali `python pipeline.py` dijalankan, dengan verifikasi otomatis yang memastikan jumlah baris setiap tabel SQL identik dengan berkas Parquet Silver dan Gold (`silver=3897`, `panel=1482`, `tabel_nasional=67`, `rekonsiliasi_nasional=48`).

## Integrasi dan Rekonsiliasi

Bagian ini mendokumentasikan hasil integrasi dan rekonsiliasi lintas sumber pada lapisan Gold (`data/gold/rekonsiliasi_nasional.parquet`, `data/gold/gudang.duckdb`, `data/gold/panel_var192.parquet`, `data/gold/panel_var2190.parquet`, `data/gold/panel_var2191.parquet`, dan `data/gold/panel.parquet`) beserta aturan yang tercatat di `log-keputusan.csv`. Seluruh selisih dijelaskan dan **tidak dihapus** ataupun diisi secara sintetis.

### 1. Pasangan yang Dibandingkan

| ID | Seri Kiri (Utama / Panel Gold) | Seri Kanan (Pembanding / Nasional) | Cakupan & Rincian | Periode Irisan | Dasar Keputusan |
|---|---|---|---|---|---|
| **P1** | BPS `var192` — Persentase Penduduk Miskin (P0), satuan `persen` | WDI `SI.POV.NAHC` — *Poverty headcount ratio at national poverty lines*, satuan `persen` | Wilayah Indonesia (`9999`), rincian `Jumlah` (BPS) vs `Total` (WDI). Rincian `Perkotaan` & `Perdesaan` tidak dipasangkan (`K-004`). | **19 tahun** (`2007`–`2025`): `5` periode tahunan (`2007`–`2011`) + `14` semesteran (`2012`–`2025`) | `K-002`, `K-004`, `K-005`, `K-013`, `K-014` |
| **P2a** | BPS `var2190` — Jumlah Desa Mandiri (agregat 33 provinsi aktif di `panel_var2190.parquet`), satuan `desa` | BPS `var2190` — Baris Indonesia (`9999`) di `gudang.duckdb` (`silver`), satuan `desa` | Agregat nasional penjumlahan provinsi vs baris agregat nasional BPS (karena seri desa tidak memiliki pembanding WDI). | **3 tahun** (`2019`–`2021`) | `K-013`, `K-015`, `K-016` |
| **P2b** | BPS `var2191` — Jumlah Desa Tertinggal (agregat 33 provinsi aktif di `panel_var2191.parquet`: `Desa Sangat Tertinggal`, `Desa Tertinggal`, `Jumlah`), satuan `desa` | BPS `var2191` — Baris Indonesia (`9999`) di `gudang.duckdb` (`silver`), satuan `desa` | Agregat nasional penjumlahan provinsi vs baris agregat nasional BPS untuk ketiga rincian desa tertinggal. | **3 tahun** (`2019`–`2021`) | `K-007`, `K-013`, `K-015`, `K-016` |
| **P2 (Konteks)** | BPS `var2191` (`Jumlah` desa tertinggal + sangat tertinggal), satuan `desa` | BPS `var2190` (`Tidak ada` / desa mandiri), satuan `desa` | Perbandingan kontekstual antarseri desa pada 33 provinsi aktif (DKI Jakarta tidak diterbitkan; 4 DOB Papua belum terbentuk). | **3 tahun** (`2019`–`2021`) | `K-013`, `K-015`, `K-016` |

### 2. Besar Selisih pada Tabel Rekonsiliasi

#### A. Ringkasan `data/gold/rekonsiliasi_nasional.parquet` (Pencocokan Kunci Periode Persis)

Tabel `rekonsiliasi_nasional.parquet` memuat **56 baris periode** (`1996`, `1999`–`2026-S1`):
- **5 baris berstatus `Dapat dibandingkan` (`2007`–`2011`):** kedua sumber sama-sama berformat tahunan (`AAAA`). Selisih (`nilai_bps - nilai_wdi`) berada pada rentang **-0,05 s.d. +0,03 poin persentase (pp)** dengan rata-rata selisih absolut **0,026 pp**.
- **51 baris berstatus `Tidak dapat dibandingkan`:**
  - **9 baris (`1996`, `1999`–`2006`):** hanya terisi pada `nilai_wdi` (`16,0%` s.d. `23,4%`), sebelum `var192` mulai terbit tahun `2007` (`1997`–`1998` kosong di WDI sesuai `K-003`).
  - **14 baris tahunan (`2012`–`2025`):** hanya terisi pada `nilai_wdi` (`8,5%` s.d. `12,0%`) karena kunci periode WDI berformat `AAAA`.
  - **27 baris semesteran (`2012-S1` s.d. `2025-S2`, tanpa `2023-S2`):** hanya terisi pada `nilai_bps` (`8,25%` s.d. `11,96%`) karena kunci periode BPS berformat `AAAA-S1` dan `AAAA-S2` (`K-014`).
  - **1 baris (`2026-S1`):** hanya terisi pada `nilai_bps` (`8,07%`) karena data WDI berakhir pada `2025` (`K-005`).

#### B. Rekonsiliasi Lengkap Pasangan P1 (`var192` Indonesia vs WDI `SI.POV.NAHC`, 2007–2025)

Berdasarkan baris nasional (`wilayah_kode = 9999`) pada `data/gold/gudang.duckdb` (`silver`) dan `rekonsiliasi_nasional.parquet`, pembandingan WDI terhadap **BPS Tahunan (`2007`–`2011`)** dan **BPS Semester 1 / Maret (`2012`–`2025`)** serta **BPS Semester 2 / September (`2012`–`2025`)** menghasilkan selisih (`BPS - WDI`) sebagai berikut:

| Tahun | BPS (`var192` Tahunan / S1) | BPS (`var192` S2) | WDI (`SI.POV.NAHC`) | Selisih `BPS (Tahunan/S1) - WDI` (pp) | Selisih `BPS (S2) - WDI` (pp) | Status di `rekonsiliasi_nasional.parquet` | Kategori Penjelasan |
|---|---:|---:|---:|---:|---:|---|---|
| 2007 | 16,58 | — | 16,6 | -0,02 | — | Dapat dibandingkan | `metode` (pembulatan 1 desimal) |
| 2008 | 15,42 | — | 15,4 | +0,02 | — | Dapat dibandingkan | `metode` (pembulatan 1 desimal) |
| 2009 | 14,15 | — | 14,2 | -0,05 | — | Dapat dibandingkan | `metode` (pembulatan 1 desimal) |
| 2010 | 13,33 | — | 13,3 | +0,03 | — | Dapat dibandingkan | `metode` (pembulatan 1 desimal) |
| 2011 | 12,49 | — | 12,5 | -0,01 | — | Dapat dibandingkan | `metode` (pembulatan 1 desimal) |
| 2012 | 11,96 (S1) | 11,66 | 12,0 | -0,04 | -0,34 | Tidak dapat dibandingkan (`2012` vs `2012-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2013 | 11,37 (S1) | 11,47 | 11,4 | -0,03 | +0,07 | Tidak dapat dibandingkan (`2013` vs `2013-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2014 | 11,25 (S1) | 10,96 | 11,3 | -0,05 | -0,34 | Tidak dapat dibandingkan (`2014` vs `2014-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2015 | 11,22 (S1) | 11,13 | 11,2 | +0,02 | -0,07 | Tidak dapat dibandingkan (`2015` vs `2015-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2016 | 10,86 (S1) | 10,70 | 10,9 | -0,04 | -0,20 | Tidak dapat dibandingkan (`2016` vs `2016-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2017 | 10,64 (S1) | 10,12 | 10,6 | +0,04 | -0,48 | Tidak dapat dibandingkan (`2017` vs `2017-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2018 | 9,82 (S1) | 9,66 | 9,8 | +0,02 | -0,14 | Tidak dapat dibandingkan (`2018` vs `2018-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2019 | 9,41 (S1) | 9,22 | 9,4 | +0,01 | -0,18 | Tidak dapat dibandingkan (`2019` vs `2019-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2020 | 9,78 (S1) | 10,19 | 9,8 | -0,02 | +0,39 | Tidak dapat dibandingkan (`2020` vs `2020-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2021 | 10,14 (S1) | 9,71 | 10,1 | +0,04 | -0,39 | Tidak dapat dibandingkan (`2021` vs `2021-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2022 | 9,54 (S1) | 9,57 | 9,5 | +0,04 | +0,07 | Tidak dapat dibandingkan (`2022` vs `2022-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2023 | 9,36 (S1) | — | 9,4 | -0,04 | — | Tidak dapat dibandingkan (`2023` vs `2023-S1`) | `metode` (kunci periode + pembulatan S1); `cakupan` (`2023-S2` tidak terbit) |
| 2024 | 9,03 (S1) | 8,57 | 9,0 | +0,03 | -0,43 | Tidak dapat dibandingkan (`2024` vs `2024-S1`) | `metode` (kunci periode + pembulatan S1) |
| 2025 | 8,47 (S1) | 8,25 | 8,5 | -0,03 | -0,25 | Tidak dapat dibandingkan (`2025` vs `2025-S1`) | `metode` (kunci periode + pembulatan S1) |

- **Bukti pilihan semester WDI (`K-014`):** Untuk `14` tahun (`2012`–`2025`), `BPS S1 - WDI` memiliki rentang selisih **-0,05 s.d. +0,04 pp** (rata-rata absolut **0,032 pp**), sedangkan `BPS S2 - WDI` (`13` tahun) memiliki rentang **-0,48 s.d. +0,39 pp** (rata-rata absolut **0,258 pp**). Pada keseluruhan **19 tahun irisan (`2007`–`2025`)**, selisih `BPS (Tahunan/S1) - WDI` tidak pernah melampaui **0,05 pp** (rata-rata absolut **0,031 pp**), yang membuktikan WDI `SI.POV.NAHC` menggunakan angka **Semester 1 (Maret)** BPS yang dibulatkan ke 1 desimal.

#### C. Rekonsiliasi Seri Desa (`var2190` & `var2191`, 2019–2021)

Penjumlahan 33 provinsi aktif di panel Gold (`panel_var2190.parquet`, `panel_var2191.parquet`, dan `panel.parquet`) dibandingkan dengan baris Indonesia (`9999`) di `gudang.duckdb`:

| Seri & Rincian | Tahun | Agregat 33 Provinsi (Gold) | Baris Indonesia (`9999`, BPS) | Selisih (Gold − BPS) | Selisih Kontekstual (`var2191 Jumlah - var2190`) | Kategori Penjelasan |
|---|---:|---:|---:|---:|---:|---|
| `var2190` (`Tidak ada` / Desa Mandiri) | 2019 | 1.444 | 1.444 | 0 | — | — |
| `var2190` (`Tidak ada` / Desa Mandiri) | 2020 | 2.310 | 2.310 | 0 | — | — |
| `var2190` (`Tidak ada` / Desa Mandiri) | 2021 | 2.906 | 2.906 | 0 | — | — |
| `var2191` (`Desa Sangat Tertinggal`) | 2019 | 6.180 | 6.180 | 0 | — | `definisi` (subkategori) |
| `var2191` (`Desa Sangat Tertinggal`) | 2020 | 5.469 | 5.469 | 0 | — | `definisi` (subkategori) |
| `var2191` (`Desa Sangat Tertinggal`) | 2021 | 5.061 | 5.061 | 0 | — | `definisi` (subkategori) |
| `var2191` (`Desa Tertinggal`) | 2019 | 12.972 | 12.972 | 0 | — | `definisi` (subkategori) |
| `var2191` (`Desa Tertinggal`) | 2020 | 9.777 | 9.777 | 0 | — | `definisi` (subkategori) |
| `var2191` (`Desa Tertinggal`) | 2021 | 8.154 | 8.154 | 0 | — | `definisi` (subkategori) |
| `var2191` (`Jumlah`: Sangat Tertinggal + Tertinggal) | 2019 | 19.152 | 19.152 | 0 | 17.708 | `definisi` (`var2191` vs `var2190`); `cakupan` (33 provinsi) |
| `var2191` (`Jumlah`: Sangat Tertinggal + Tertinggal) | 2020 | 15.246 | 15.246 | 0 | 12.936 | `definisi` (`var2191` vs `var2190`); `cakupan` (33 provinsi) |
| `var2191` (`Jumlah`: Sangat Tertinggal + Tertinggal) | 2021 | 13.215 | 13.215 | 0 | 10.309 | `definisi` (`var2191` vs `var2190`); `cakupan` (33 provinsi) |

### 3. Penjelasan Setiap Kategori Selisih

1. **`metode` (Metode Pengukuran, Penyajian, dan Resolusi Periode):**
   Seluruh selisih numerik pada pasangan `P1` (`2007`–`2025`, rentang `-0,05` s.d. `+0,04` pp, rata-rata absolut `0,031` pp) berasal dari perbedaan presisi angka (BPS 2 desimal vs WDI 1 desimal) dan pemilihan periode tahunan WDI yang mengambil rilis Semester 1 (Maret) BPS sejak `2012`. Pada `rekonsiliasi_nasional.parquet`, perbedaan format periode (`AAAA` di WDI vs `AAAA-S1`/`AAAA-S2` di BPS) membuat `41` baris (`14` tahunan WDI + `27` semesteran BPS) pada `2012`–`2025` terpisah barisnya sesuai aturan non-agregasi semester (`K-014`).
2. **`cakupan` (Cakupan Periode, Rincian, dan Wilayah):**
   - *Periode:* WDI `SI.POV.NAHC` memiliki `9` observasi pra-2007 (`1996`, `1999`–`2006`) yang belum ada di BPS `var192`, sementara `2026-S1` (`8,07%`) hanya tersedia di BPS (`K-005`), `2023-S2` tidak diterbitkan BPS (`K-016`), dan `1997`–`1998` kosong di WDI (`K-003`).
   - *Rincian:* Rincian `Perkotaan` dan `Perdesaan` `var192` tidak dipasangkan dengan WDI karena `SI.POV.NAHC` hanya menyediakan angka agregat nasional (`K-004`).
   - *Wilayah:* Agregat Gold `var2190` dan `var2191` identik dengan baris Indonesia (`selisih = 0`), dengan cakupan `33` dari `38` provinsi karena DKI Jakarta tidak memiliki desa (`tidak_diterbitkan`/`kosong`, `K-015`, `K-016`) dan 4 DOB Papua baru terbentuk setelah `2021` (`belum_ada`/`belum_terbit`, `K-001`, `K-015`, `K-016`).
3. **`definisi` (Definisi Indikator dan Klasifikasi Kategori):**
   Pada pasangan `P1`, BPS `var192` (`10.1.1(f)` di berkas, kode SDG global `1.2.1`) dan WDI `SI.POV.NAHC` (`1.2.1`) mengukur konsep garis kemiskinan nasional yang sama sehingga tidak ada selisih definisi. Sebaliknya, pada pasangan kontekstual `P2`, perbedaan besar antara `var2191` (`19.152` → `13.215` desa) dan `var2190` (`1.444` → `2.906` desa) mencerminkan perbedaan definisi status desa (tertinggal/sangat tertinggal vs mandiri). Pada `var2190` dan `var2191`, perbedaan sumber kerangka desa antara `2020` (*Updating Podes 2020* / Kepmendagri 146/2020) dan `2021` (*Pendataan Podes 2021*) telah ditandai sebagai `patahan_seri` di `panel.parquet` (`K-015`).
4. **`vintage` (Versi Rilis / Snapshot Data):**
   Data mentah BPS hanya tersedia dalam satu *snapshot* (`2026-10-20`, dengan pembaruan `var192` tanggal `2026-08-05` dan `var2190`/`var2191` tanggal `2019-12-01`), sehingga revisi antar-*snapshot* BPS belum dapat diuji (`K-010`, `K-012`). Keselarasan angka WDI dengan BPS `var192` hingga `2025-S1` (`8,47%` vs `8,5%`) menunjukkan tidak ada ketertinggalan *vintage* pada rilis `2026-10-20`; analisis revisi antar-142 rilis arsip WDI akan diperdalam pada Tahap 7.
5. **`belum terjelaskan` (Selisih yang Belum Terjelaskan):**
   **Tidak ada (`0` observasi)** selisih rekonsiliasi pada pasangan `P1` maupun agregat desa (`P2a`, `P2b`) yang masuk kategori `belum terjelaskan` — seluruh deviasi numerik pada `2007`–`2025` terjelaskan oleh pembulatan `1` desimal (`|selisih| <= 0,05` pp) dan agregat desa sama persis (`selisih = 0`). *(Catatan: penurunan serentak `var192` pada tahun `2008` di 33 provinsi dicatat sebagai indikasi patahan seri internal seri `var192` pada `K-006` yang menunggu verifikasi metodologi sumber, namun pada rekonsiliasi nasional `2008`, BPS `15,42%` vs WDI `15,4%` tetap hanya berselisih pembulatan `+0,02` pp.)*

## Validasi dan Reproduksibilitas

Validasi otomatis dijalankan melalui modul `src/validasi/__init__.py` setiap kali `python pipeline.py` dieksekusi. Seluruh **19 aturan pemeriksaan** pada lapisan Silver dan Gold berstatus **LOLOS (0 gagal)**:

| Tahap | Aturan | Status | Hasil Aktual |
||||||||||||||||
| Silver | `rentang_var2191` | LOLOS | `var2191` : `306` nilai diperiksa (`>= 0`). |
| Silver | `rentang_var2190` | LOLOS | `var2190` : `102` nilai diperiksa (`>= 0`. |
| Silver | `rentang_var192` | LOLOS | `var192` : `3.461` nilai diperiksa (`0-100` persen). |
| Silver | `rentang_SI.POV.NAHC` | LOLOS | `SI.POV.NAHC` : `28` nilai diperiksa (`0-100` persen). |
| Silver | `keunikan_kunci` | LOLOS | `0` baris duplikat pada kunci `(sumber, seriekode, wilayah_kode, periode, rincian)`. |
| Silver | `konsistensi_satuan` | LOLOS | `0` satuan tidak sesuai (`persen` untuk `var192`/`SI.POV.NAHC`, `desa` untuk `var2190`/`var2191`). |
| Silver | `konsistensi_periode` | LOLOS | `0` format periode tidak sesuai (`AAAA` atau `AAAA-S1`/`AAAA-S2`). |
| Silver | `penjumlahan_rincian_desa` | LOLOS | `102` kelompok wilayah-tahun `var2191` diperiksa; `0` kelompok berselisih terhadap rincian `Jumlah`. |
| Gold | `kelengkapan_panel` | LOLOS | `panel_provinsi.parquet` memiliki `1.368` baris dan `17` kolom. |
| Gold | `keunikan_panel` | LOLOS | `0` baris duplikat pada kunci `.wilayah_kode, periode)`. |
| Gold | `nilai_panel` | LOLOS | `7` kolom indikator panel provinsi lolos pemeriksaan domain. |
| Gold | `kelengkapan_panel_panjang` | LOLOS | `panel.parquet` memiliki `1.482` boris (`1.329` terisi, `153` kosong grid). |
| Gold | `keunikan_panel_panjang` | LOLOS | `0` baris duplikat pada kunci `(indikator, rincian, wilayah_kode, periode)`. |
| Gold | `konsistensi_status_panel_panjang` | LOLOS | Seluruh status sel (`terisi`, `belum_ada`, `batas_lama`, `tidak_diterbitkan`) konsisten dengan nilai. |
| Gold | `kelengkapan_rekonsiliasi` | LOLOS | `rekonsiliasi_nasional.parquet` memiliki `48` baris (`3` pasangan aktif). |
| Gold | `konsistensi_selisih` | LOLOS | `25` pasangan nilai rekonsiliasi terverifikasi (`selisih_median = -0,01` pp pada P1). |
| Gold | `penanda_sel_panel_var192` | LOLOS | `panel_var192.parquet`: `1.254` baris (`38` provinsi × `33` periode) tanpa imputasi celah. |
| Gold | `penanda_sel_panel_var2190` | LOLOS | `panel_var2190.parquet`: `114` boris (`38` provinsi × `3` periode) tanpa imputasi celah. |
| Gold | `penanda_sel_panel_var2191` | LOLOS | `panel_var2191.parquet`: `114` baris (`38` provinsi × `3\ periode) tanpa imputasi celah.

### Ringkasan Keluaran & Waktu Eksekusi Pipeline

Pengujian reproduksi dari kondisi bersih (`data/silver/` dan `data/gold/` kosong) menghasilkan artefak deterministik dengan waktu eksekusi total sekitar **5-25 detik** (bergantung perangkat keras):
- **Ekstraksi (`data/raw/):** `11/11` berkas cocok dengan `MANIFEST.csv` (`7` borkas observasi = `7.804` boris; `4` berkas metadata = `74` entri).
- **Lapisan Silver (`data/silver/silver.parquet`):** `3.897` baris, `11` olom, `4` seri, `39` wilayah (`38` provinsi + `9999` Indonesia).
- **Lapisan Gold (`data/gold/):** `panel.parquet` (`1.482` baris), `panel_lebar.parquet` (`1.230` baris), `panel_provinsi.parquet` (`1.368` baris), `panel_var192.parquet` (`1.254` boris), `panel_var2190.parquet` (`114` boris), `panel_var2191.parquet` (`114` boris), `tabel_nasional.parquet` (`67` boris), `rekonsiliasi_nasional.parquet` (`48` baris), serta gudang analitik DuckDB `gudang.duckdb` (`5` tabel: `seri`, `silver`, `panel`, `tabel_nasional`, `rekonsiliasi_nasional`).

### Perintah Reproduksi

Seluruh hasil dapat dibangun ulang dari awal menggunakan urutan perintah berikut:

```bash
git clone https://github.com/dafaelpriza/capstone-dw-kelompok-15.git && cd capstone-dw-kelompok-15
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 15
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

### Keterbatasan yang Tersisa

1. **Snapshot BPS Tunggal:** Paket data kasus hanya memuat satu snapshot tanggal `2026-10-20`, sehingga pelacakan revisi historis antar-rilis BPS maupun verifikasi empiris penyebab penurunan serentak `var192` pada tahun `2008` belum dapat dilakukan (`K-006`, `K-010`).
2. **Analisis Arsip Historis WDI:** Pembandingan baru menggunakan rilis WDI dalam paket kasus (`2007`–`2025`), sedangkan perbandingan lintas-rilis arsip historis WDI (`142` arsip) belum dikerjakan pada ruang lingkup proyek ini.
3. **Tolok Ukur Skala (Benchmarking) Pandas vs DuckDB/Dask:** Gudang relasional DuckDB (`gudang.duckdb`) telah diimplementasikan dengan skema DDL borkunci primer, namun pengujian tolok ukur kecepatan kueri skala besar antara pandas, DuckDB, dan Dask belum dilakukan.
4. **Duplikasi Penyimpanan SQLite & DuckDB:** Berkas `gold.sqlite` masih dipertahankan untuk kompatibilitas skrip awal di samping `gudang.duckdb` sebagai gudang utama.

## Pembagian Kerja

Tim Cakrawal terdiri atas enam anggota dengan pembagian komponen, tugas sampingan, dan kontribusi penyusunan laporan akhir berikut:

| Anggota | NIM | Komponen Utama | Tugas Sampingan | Bagian Laporan yang Ditulis |
||||||||||||||||
| Dafa Elpriza | `124450131` | Ekstraksi dan Lineage | Integrator | *Ringkasan*, *Data dan Lineage*, *Validasi dan Reproduksibilitas*, serta laporan individu `124450131.md` |
| Manuel Frederika | `124450123` | Ekstraksi dan Lineage | Penjaga Data dan Evaluasi | *Data dan Lineage* (pemetaan katalog wilayah & metadata), serta laporan individu `124450123.md` |
| Helmy Surya Pratama | `124450042` | Profil dan Pembersihan | Reproduksi dan Demo | *Masalah Data dan Penanganannya* (profil, outlier, patahan seri, duplikasi, konsistensi), serta laporan individu `124450042.md` |
| Afghanis Nursholehatunnisa | `124450033` | Transformasi dan Panel | Analis Utama | *Masalah Data dan Penanjanannya* (aturan grid panel & penanda sel `K-012`–`K-015`), serta laporan individu `124450033.md` |
| Ghiyats Thabularasa M | `124450067` | Integrasi, Penyimpanan, dan Skala | Koordinator | *Data dan Lineage* (pilihan basis data DuckDB), *Integrasi dan Rekonsiliasi*, *Pembagian Kerja*, serta laporan individu `124450067.md` |
| Najwa Putri Yopu | `124450039` | Validasi dan Dokumentasi | Penjaga Data dan Evaluasi | *Validasi dan Reproduksibilitas* (19 aturan validasi & kualitas dokumentasi), serta laporan individu `124450039.md` |
