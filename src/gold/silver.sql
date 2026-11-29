CREATE TABLE IF NOT EXISTS seri (
    seri_kode VARCHAR PRIMARY KEY,
    nama VARCHAR NOT NULL,
    satuan VARCHAR NOT NULL,
    sdg_kode VARCHAR,
    cakupan VARCHAR NOT NULL,
    sumber VARCHAR NOT NULL,
    kode_sumber VARCHAR NOT NULL,
    batas_bawah DOUBLE,
    batas_atas DOUBLE,
    rujukan_tahun DOUBLE,
    catatan VARCHAR
);

CREATE TABLE IF NOT EXISTS silver (
    sumber VARCHAR NOT NULL,
    seri_kode VARCHAR NOT NULL REFERENCES seri(seri_kode),
    wilayah_kode INTEGER NOT NULL,
    nama_wilayah VARCHAR NOT NULL,
    periode VARCHAR NOT NULL,
    jenis_periode VARCHAR NOT NULL CHECK (jenis_periode IN ('tahun', 'semester', 'triwulan', 'bulan')),
    rincian VARCHAR NOT NULL,
    nilai DOUBLE NOT NULL,
    satuan VARCHAR NOT NULL,
    sdg_kode VARCHAR,
    batas_bawah DOUBLE,
    batas_atas DOUBLE,
    rujukan_tahun DOUBLE,
    _berkas_raw VARCHAR NOT NULL,
    _sha256_raw VARCHAR NOT NULL CHECK (length(_sha256_raw) = 64),
    PRIMARY KEY (sumber, seri_kode, wilayah_kode, periode, rincian, _berkas_raw),
    CHECK (batas_bawah IS NULL OR batas_atas IS NULL OR batas_bawah <= nilai),
    CHECK (batas_bawah IS NULL OR batas_atas IS NULL OR nilai <= batas_atas),
    CHECK (wilayah_kode = 9999 OR wilayah_kode BETWEEN 1100 AND 9799)
);

CREATE TABLE IF NOT EXISTS panel (
    indikator VARCHAR NOT NULL,
    seri_kode VARCHAR NOT NULL,
    rincian VARCHAR NOT NULL,
    wilayah_kode INTEGER NOT NULL,
    nama_wilayah VARCHAR NOT NULL,
    periode VARCHAR NOT NULL,
    jenis_periode VARCHAR NOT NULL,
    nilai DOUBLE,
    satuan VARCHAR NOT NULL,
    status_sel VARCHAR NOT NULL,
    penanda VARCHAR,
    rujukan_tahun DOUBLE,
    _berkas_raw VARCHAR,
    _sha256_raw VARCHAR,
    PRIMARY KEY (indikator, rincian, wilayah_kode, periode)
);

CREATE TABLE IF NOT EXISTS tabel_nasional (
    periode VARCHAR NOT NULL,
    tahun VARCHAR NOT NULL,
    jenis_periode VARCHAR NOT NULL,
    seri_kode VARCHAR NOT NULL,
    sumber VARCHAR NOT NULL,
    peran_seri VARCHAR NOT NULL,
    nilai_nasional DOUBLE,
    satuan VARCHAR NOT NULL,
    asal_angka VARCHAR NOT NULL,
    aturan_agregasi VARCHAR NOT NULL,
    _berkas_raw VARCHAR,
    _sha256_raw VARCHAR,
    PRIMARY KEY (periode, seri_kode, sumber)
);

CREATE TABLE IF NOT EXISTS rekonsiliasi_nasional (
    pasangan_id VARCHAR NOT NULL,
    seri_utama VARCHAR NOT NULL,
    seri_pembanding VARCHAR NOT NULL,
    periode VARCHAR NOT NULL,
    nilai_utama DOUBLE,
    nilai_pembanding DOUBLE,
    nilai_bps DOUBLE,
    nilai_wdi DOUBLE,
    selisih DOUBLE,
    status VARCHAR NOT NULL,
    kategori_penjelasan VARCHAR,
    dugaan_dan_bukti VARCHAR,
    PRIMARY KEY (pasangan_id, periode)
);
