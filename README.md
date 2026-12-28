# Earthquake Data Analytics Platform

Proyek akhir mata kuliah Infrastruktur dan Platform Sains Data (IPSD) ini mengolah data gempa dunia dari [USGS Earthquake Catalog](https://earthquake.usgs.gov/fdsnws/event/1/). Pada pengujian 28 Desember 2026, notebook menghasilkan 1.831 baris data untuk periode 21–27 Desember 2026 UTC.

## Arsitektur

![Alur data dari USGS ke notebook, PySpark, Supabase, dan Streamlit](docs/arsitektur-ipsd.png)

Pengambilan data, konversi GeoJSON ke tabel, dan pembacaan ulang kedua berkas sudah diuji. Tahap berikutnya mencakup validasi dengan PySpark, penyimpanan dan audit di Supabase, serta visualisasi melalui Streamlit.

## Data untuk pengolahan

Gunakan [earthquake_flattened.csv](data/earthquake_flattened.csv) sebagai masukan PySpark. Baris pertama berisi nama kolom. Baca `event_id` sebagai teks dan pertahankan zona waktu UTC saat mengubah `time_utc` menjadi timestamp.

| Kolom | Isi |
| --- | --- |
| `event_id` | ID kejadian dari USGS |
| `time_utc` | Waktu kejadian dalam UTC |
| `magnitude` | Magnitudo gempa |
| `place` | Deskripsi lokasi, dapat kosong |
| `latitude`, `longitude` | Lintang dan bujur dalam derajat |
| `depth_km` | Kedalaman dalam kilometer |
| `status` | Status peninjauan USGS |
| `tsunami` | Nilai indikator tsunami dari USGS |
| `url` | Tautan ke halaman kejadian |

[earthquake_raw.json](data/earthquake_raw.json) berisi daftar objek Feature yang digabungkan dari tujuh respons harian. Berkas ini dapat digunakan untuk menelusuri data asal berdasarkan ID kejadian.

## Hasil pemeriksaan awal

Jendela pengujian dimulai pada 21 Desember 2026 pukul 00.00 UTC dan berakhir sebelum 28 Desember 2026 pukul 00.00 UTC. Setiap permintaan berakhir satu milidetik sebelum tengah malam berikutnya agar batas hari tidak dihitung dua kali.

| Pemeriksaan | Hasil |
| --- | ---: |
| Jumlah objek JSON | 1.831 |
| Jumlah baris CSV | 1.831 |
| Jumlah kolom CSV | 10 |
| ID duplikat | 0 |
| Kejadian di luar jendela UTC | 0 |
| Nilai kosong pada kolom place | 1 |

Baris dengan lokasi kosong tetap disimpan agar penanganannya dapat diuji di PySpark.

## Menjalankan notebook

Jika hanya ingin mengolah data periode 21–27 Desember, gunakan CSV yang sudah tersedia. **Menjalankan seluruh notebook akan menimpa CSV dan JSON** dengan data tujuh hari UTC penuh sebelum tanggal eksekusi. Salin berkas lama terlebih dahulu jika ingin menyimpan kedua periode.

1. Buka terminal di folder utama proyek. Pastikan Python dan pip tersedia.
2. Jalankan `python -m pip install notebook requests pandas`.
3. Jalankan `python -m notebook` dan buka [01_data_ingestion.ipynb](notebooks/01_data_ingestion.ipynb).
4. Dengan koneksi internet aktif, jalankan sel secara berurutan dari folder `notebooks`.
5. Periksa jumlah data harian, rentang UTC, dan hasil pembacaan ulang berkas di folder `data`. Jumlah kejadian dapat berubah pada setiap pengambilan.

## Riwayat pengerjaan tahap awal

| Kontribusi Afifa Najwa Azzahra | Commit |
| --- | --- |
| Pengambilan data USGS dan pembagian jendela UTC | [2ff0af9](https://github.com/AfifaNajwa/final-project-ipsd/commit/2ff0af9) |
| Penyimpanan JSON dan CSV | [1edd1ce](https://github.com/AfifaNajwa/final-project-ipsd/commit/1edd1ce) |
| Diagram arsitektur awal | [3ee8726](https://github.com/AfifaNajwa/final-project-ipsd/commit/3ee8726) |
