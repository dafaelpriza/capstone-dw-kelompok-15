# Capstone Data Wrangling — Kasus 15 (Kelompok 15)

Repositori ini memuat alur kerja *data wrangling* mulai dari pengunduhan data hingga pembentukan panel Gold, pemuatan basis data SQL, dan rekonsiliasi data untuk Kasus 15.

## Pertanyaan yang Dijawab
- Bagaimana menyatukan data lintas sumber dan periode ke dalam struktur yang konsisten tanpa menghilangkan informasi penting?
- Bagaimana membentuk panel Gold dengan tepat satu nilai per sel (provinsi × periode untuk kemiskinan dan provinsi × tahun untuk desa) sambil mempertahankan penanda outlier dan patahan dari Sprint 1?
- Bagaimana memastikan hasil transformasi Silver, panel Gold, dan tabel SQL selaras melalui proses rekonsiliasi serta terdokumentasi di `log-keputusan.csv`?

## Sumber Data
- Dataset resmi yang diunduh otomatis melalui `python unduh_data.py --kasus 15` (mencakup indikator kemiskinan dan desa sesuai spesifikasi Kasus 15) beserta data pendukung jumlah desa per provinsi bila diperlukan untuk normalisasi antarprovinsi.

## Alur Bronze → Silver → Gold → SQL → Rekonsiliasi
1. **Bronze:** Penyimpanan data mentah hasil unduhan dari sumber resmi sebelum transformasi.
2. **Silver:** Pembersihan, standarisasi skema/tipe data, penanganan periode/rincian, serta penandaan outlier dan patahan.
3. **Gold:** Pemilihan tepat satu nilai per sel di `src/gold/` yang dipanggil langsung oleh `pipeline.py` (snapshot terbaru, rincian utama masuk panel Gold sedangkan rincian pemecah tetap di Silver, panel provinsi × periode untuk kemiskinan, panel provinsi × tahun untuk desa, serta mempertahankan penanda outlier dan patahan), seluruhnya dicatat pada `log-keputusan.csv` (`tahap = gold`).
4. **SQL:** Pemuatan struktur tabel dan data hasil pengolahan ke basis data SQL sesuai skema proyek.
5. **Rekonsiliasi:** Pemeriksaan kesesuaian jumlah baris, nilai kunci, dan ringkasan metrik antar-lapisan data.

## Temuan Utama
- Pemisahan aturan pemilihan sel di `src/gold/` mencegah duplikasi nilai pada kunci panel sekaligus menjaga rincian pendukung tetap tersedia di Silver.
- Mempertahankan penanda outlier dan patahan ke lapisan Gold mencegah hilangnya sinyal perubahan metodologi/wilayah pada analisis lanjutan.
- Pencatatan setiap aturan pemilihan beserta jumlah baris Silver yang tersaring di `log-keputusan.csv` membuat proses transformasi dapat diaudit dan direproduksi.

## Struktur Folder
- `src/gold/` — Modul aturan pemilihan dan pembentukan panel Gold yang dipanggil oleh `pipeline.py`.
- `src/common/` — Utilitas bersama termasuk pemeriksaan skema (`src.common.skema`).
- `data/` — Direktori data (`data/silver/` dan keluaran panel; `data/raw/` diabaikan di Git).
- `reports/` — Ringkasan laporan dan metrik hasil pemrosesan.
- `pipeline.py` — Orkestrasi utama alur pemrosesan data.
- `unduh_data.py` — Skrip pengunduhan data untuk kasus yang dipilih.
- `log-keputusan.csv` — Log keputusan tiap tahap pengolahan termasuk `gold`.
- `AI_LOG.md` — Catatan penggunaan asisten AI selama pengerjaan proyek.

## Anggota Tim
- Helmy Surya Pratama (124450033)
- Dafa Elpriza (124450131)
- Manuel Frederika (124450039)
- Afghanis Nursholehatunnisa (124450042)
- Najwa Putri Yopu (124450123)
- Ghiyats Thabularasa M (124450067)

## Laporan dan Log AI
- Laporan proyek: lihat berkas laporan pada repositori atau tautan laporan kelompok.
- Catatan penggunaan AI: [AI_LOG.md](AI_LOG.md)

## Cara menjalankan ulang

```bash
git clone <url-repo-tim> && cd <nama-repo>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 15
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```
