# Analisis Penjualan - Praktikum Data Lakehouse

Tugas praktikum Data Lakehouse (Modul 6) di UTDI. Di sini saya menggabungkan empat tabel (penjualan, produk, pemasok, dan toko) memakai pandas, lalu meringkas hasilnya per produk, per pemasok, dan per toko. Datanya data latihan dari praktikum, bukan data asli.

Navelia Ramadhan, NIM 245410073, IF-2, Universitas Teknologi Digital Indonesia

## Isi repo

- `src/lakehouse.py` : kode praktikum, dari langkah 1 sampai 18 dan Tugas 1-5
- `praktikum_lakehouse/pertemuan_06/` : file CSV hasil (raw, processed, output)
- `hasil/` : screenshot hasil dari Google Colab
- `requirements.txt` : pandas dan pyarrow

## Cara menjalankan

```
pip install -r requirements.txt
python src/lakehouse.py
```

Folder dan file CSV akan dibuat otomatis. File parquet juga dibuat, makanya butuh pyarrow.

## Yang dikerjakan

1. Membuat data mentah: produk, pemasok, dan penjualan (CSV)
2. Menghitung `total_nilai` = jumlah x harga_satuan
3. Menggabungkan penjualan dengan produk, lalu dengan pemasok, memakai left join
4. Mengecek data yang tidak punya pasangan
5. Membuat ringkasan per produk dan per pemasok
6. Menyimpan hasil ke CSV dan parquet, lalu mengecek ulang
7. Tugas: tambah data toko, gabung dengan toko, ringkasan per toko, cek data tidak terhubung, dan tabel analitis

## Hasil

Dari 8 transaksi, ada satu yang produknya tidak ada di tabel produk, yaitu TRX008 dengan produk PRD009. Transaksi ini tidak saya hapus. Hasil left join-nya tetap ada dengan nilai kosong (NaN), diberi status "tidak ditemukan", dan disimpan di file terpisah supaya bisa dicek lagi.

- Transaksi awal dan hasil integrasi sama-sama 8, tidak ada ID transaksi ganda
- Total penjualan Rp409.000
- Ringkasan pemasok (7 transaksi yang ditemukan): CV Pangan Utama 279.000, PT Distribusi Sejahtera 20.000, CV Bersih Sentosa 98.000
- Ringkasan toko: Toko Janti 248.000, Toko Demangan 44.000, Toko Bantul 117.000

Total pemasok (397.000) lebih kecil dari total penjualan (409.000) karena TRX008 tidak punya pemasok.

Screenshot hasilnya ada di folder `hasil`, misalnya:

![data tanpa pasangan](hasil/08a-data-tanpa-pasangan-1.jpg)
![validasi](hasil/16-validasi.jpg)
![ringkasan pemasok](hasil/13-ringkasan-pemasok.jpg)
![ringkasan toko](hasil/tugas3-ringkasan-toko.jpg)

Di Tugas 4, hasilnya disimpan ke nama file yang sama dengan langkah 14 (`transaksi_tanpa_referensi_produk.csv`), jadi isi akhir file itu adalah TRX999.

## Kesimpulan

Left join menjaga semua transaksi tetap ada walaupun ada produk yang tidak terdaftar. Data yang tidak cocok sebaiknya dicatat dulu, bukan langsung dihapus, karena bisa jadi itu transaksi yang sah.
