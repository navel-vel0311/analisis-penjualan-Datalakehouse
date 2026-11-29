# Praktikum Data Lakehouse (Modul 6) - Navelia Ramadhan, 245410073
# Jalankan: python src/lakehouse.py
from pathlib import Path

import pandas as pd

# 1. Menyiapkan pustaka dan folder kerja
print("Versi pandas:", pd.__version__)
print("Pustaka berhasil disiapkan")

folder_utama = Path("praktikum_lakehouse/pertemuan_06")
folder_raw = folder_utama / "data" / "raw"
folder_processed = folder_utama / "data" / "processed"
folder_output = folder_utama / "output"

for folder in [folder_raw, folder_processed, folder_output]:
    folder.mkdir(parents=True, exist_ok=True)

print("Folder kerja berhasil dibuat")

# 2. Membuat data produk
data_produk = """id_produk,nama_produk,kategori,harga,id_pemasok
PRD001,Beras 5 kg,Sembako,75000,SUP01
PRD002,Gula 1 kg,Sembako,18000,SUP01
PRD003,Minyak Goreng 1 L,Sembako,20000,SUP02
PRD004,Sabun Mandi,Perawatan,6000,SUP03
PRD005,Sampo 170 ml,Perawatan,22000,SUP03
PRD006,Pasta Gigi,Perawatan,15000,SUP03"""

file_produk = folder_raw / "produk.csv"
file_produk.write_text(data_produk, encoding="utf-8")
print("File produk tersimpan di:", file_produk)

df_produk = pd.read_csv(file_produk)
print(df_produk, end="\n\n")

# 3. Membuat data pemasok
data_pemasok = """id_pemasok,nama_pemasok,kota,status
SUP01,CV Pangan Utama,Yogyakarta,aktif
SUP02,PT Distribusi Sejahtera,Sleman,aktif
SUP03,CV Bersih Sentosa,Bantul,aktif
SUP04,UD Minuman Segar,Kulon Progo,aktif"""

file_pemasok = folder_raw / "pemasok.csv"
file_pemasok.write_text(data_pemasok, encoding="utf-8")

df_pemasok = pd.read_csv(file_pemasok)
print(df_pemasok, end="\n\n")

# 4. Membuat data penjualan (TRX008 pakai PRD009, tidak ada di tabel produk)
data_penjualan = """id_transaksi,tanggal,id_toko,id_produk,jumlah,harga_satuan
TRX001,2026-09-20,TK001,PRD001,2,75000
TRX002,2026-09-20,TK001,PRD002,3,18000
TRX003,2026-09-20,TK002,PRD003,1,20000
TRX004,2026-09-21,TK002,PRD004,4,6000
TRX005,2026-09-21,TK001,PRD005,2,22000
TRX006,2026-09-21,TK003,PRD001,1,75000
TRX007,2026-09-22,TK003,PRD006,2,15000
TRX008,2026-09-22,TK003,PRD009,1,12000"""

file_penjualan = folder_raw / "penjualan.csv"
file_penjualan.write_text(data_penjualan, encoding="utf-8")

df_penjualan = pd.read_csv(file_penjualan)
print(df_penjualan, end="\n\n")

# 5. Memeriksa kolom kunci
print("Kolom penjualan:", df_penjualan.columns.tolist())
print("Kolom produk:", df_produk.columns.tolist())
print("Kolom pemasok:", df_pemasok.columns.tolist())

print("ID produk pada penjualan:", df_penjualan["id_produk"].unique())
print("ID produk pada produk:", df_produk["id_produk"].unique())

# 6. Menghitung nilai transaksi
df_penjualan["total_nilai"] = df_penjualan["jumlah"] * df_penjualan["harga_satuan"]
print(df_penjualan, end="\n\n")

print(df_penjualan.loc[0, "id_transaksi"])
print(df_penjualan.loc[0, "total_nilai"])

# 7. Gabung penjualan dan produk (left join)
df_penjualan_produk = pd.merge(
    df_penjualan,
    df_produk,
    on="id_produk",
    how="left",
    suffixes=("_transaksi", "_produk"),
)
print(df_penjualan_produk, end="\n\n")

print("Ukuran data penjualan:", df_penjualan.shape)
print("Ukuran setelah digabung:", df_penjualan_produk.shape)

# 8. Memeriksa data yang tidak memiliki pasangan
produk_tidak_ditemukan = df_penjualan_produk[df_penjualan_produk["nama_produk"].isna()]
print(produk_tidak_ditemukan, end="\n\n")

# 9. Menggabungkan data pemasok
df_terintegrasi = pd.merge(
    df_penjualan_produk,
    df_pemasok,
    on="id_pemasok",
    how="left",
)
print(df_terintegrasi, end="\n\n")
print("Ukuran data terintegrasi:", df_terintegrasi.shape)

# 10. Memilih kolom yang diperlukan
kolom_terpilih = [
    "id_transaksi",
    "tanggal",
    "id_toko",
    "id_produk",
    "nama_produk",
    "kategori",
    "id_pemasok",
    "nama_pemasok",
    "jumlah",
    "harga_satuan",
    "total_nilai",
]
df_terintegrasi = df_terintegrasi[kolom_terpilih].copy()
print(df_terintegrasi, end="\n\n")

# 11. Menambahkan status integrasi
df_terintegrasi["status_produk"] = (
    df_terintegrasi["nama_produk"]
    .notna()
    .map({True: "ditemukan", False: "tidak ditemukan"})
)

print(df_terintegrasi[["id_transaksi", "id_produk", "nama_produk", "status_produk"]], end="\n\n")

ringkasan_status = df_terintegrasi["status_produk"].value_counts().reset_index()
ringkasan_status.columns = ["status_produk", "jumlah_transaksi"]
print(ringkasan_status, end="\n\n")

# 12. Ringkasan per produk (transaksi yang ditemukan saja)
df_lengkap = df_terintegrasi[df_terintegrasi["status_produk"] == "ditemukan"].copy()

ringkasan_produk = (
    df_lengkap
    .groupby(["id_produk", "nama_produk", "kategori"], as_index=False)
    .agg(
        total_transaksi=("id_transaksi", "count"),
        total_unit=("jumlah", "sum"),
        total_penjualan=("total_nilai", "sum"),
    )
)
print(ringkasan_produk, end="\n\n")

# 13. Ringkasan per pemasok
ringkasan_pemasok = (
    df_lengkap
    .groupby(["id_pemasok", "nama_pemasok"], as_index=False)
    .agg(
        jumlah_produk=("id_produk", "nunique"),
        total_unit=("jumlah", "sum"),
        total_penjualan=("total_nilai", "sum"),
    )
)
print(ringkasan_pemasok, end="\n\n")

# 14. Menyimpan data yang tidak punya pasangan
file_tidak_terhubung = folder_output / "transaksi_tanpa_referensi_produk.csv"
produk_tidak_ditemukan.to_csv(file_tidak_terhubung, index=False)
print("Data tanpa referensi tersimpan di:", file_tidak_terhubung)

# 15. Menyimpan data terintegrasi dan ringkasan
file_terintegrasi_csv = folder_processed / "penjualan_terintegrasi.csv"
df_terintegrasi.to_csv(file_terintegrasi_csv, index=False)
print("Data terintegrasi CSV tersimpan di:", file_terintegrasi_csv)

# parquet butuh pyarrow
file_terintegrasi_parquet = folder_processed / "penjualan_terintegrasi.parquet"
df_terintegrasi.to_parquet(file_terintegrasi_parquet, index=False)
print("Data terintegrasi Parquet tersimpan di:", file_terintegrasi_parquet)

ringkasan_produk.to_csv(folder_output / "ringkasan_penjualan_produk.csv", index=False)
ringkasan_pemasok.to_csv(folder_output / "ringkasan_penjualan_pemasok.csv", index=False)

# 16. Memvalidasi hasil integrasi
print("Jumlah transaksi awal:", len(df_penjualan))
print("Jumlah transaksi hasil integrasi:", len(df_terintegrasi))
print("Duplikasi ID transaksi:", df_terintegrasi["id_transaksi"].duplicated().sum())
print("Total penjualan:", df_terintegrasi["total_nilai"].sum())
print("Transaksi tanpa nama produk:", df_terintegrasi["nama_produk"].isna().sum())

# 17. Membaca kembali data hasil (Parquet)
df_verifikasi = pd.read_parquet(file_terintegrasi_parquet)
print(df_verifikasi, end="\n\n")
print("Ukuran data hasil:", df_verifikasi.shape)
print("Kolom hasil:", df_verifikasi.columns.tolist())

# TUGAS 1. Menambahkan data toko
data_toko = """id_toko,nama_toko,kota,status
TK001,Toko Janti,Yogyakarta,aktif
TK002,Toko Demangan,Sleman,aktif
TK003,Toko Bantul,Bantul,aktif
TK004,Toko Wates,Kulon Progo,aktif"""

file_toko = folder_raw / "toko.csv"
file_toko.write_text(data_toko, encoding="utf-8")
print("File toko tersimpan di:", file_toko)

df_toko = pd.read_csv(file_toko)
print(df_toko, end="\n\n")

# TUGAS 2. Mengintegrasikan data toko
df_terintegrasi_toko = pd.merge(df_terintegrasi, df_toko, on="id_toko", how="left")

kolom_toko_terpilih = [
    "id_transaksi",
    "id_toko",
    "nama_toko",
    "kota",
    "id_produk",
    "jumlah",
    "total_nilai",
]
df_terintegrasi_toko = df_terintegrasi_toko[kolom_toko_terpilih].copy()
print(df_terintegrasi_toko, end="\n\n")

file_terintegrasi_toko_csv = folder_processed / "penjualan_terintegrasi_dengan_toko.csv"
df_terintegrasi_toko.to_csv(file_terintegrasi_toko_csv, index=False)
print("Data terintegrasi dengan toko tersimpan di:", file_terintegrasi_toko_csv)

# TUGAS 3. Ringkasan berdasarkan toko
ringkasan_toko = (
    df_terintegrasi_toko
    .groupby(["id_toko", "nama_toko"], as_index=False)
    .agg(
        jumlah_transaksi=("id_transaksi", "count"),
        total_unit=("jumlah", "sum"),
        total_penjualan=("total_nilai", "sum"),
    )
)
print(ringkasan_toko, end="\n\n")

file_ringkasan_toko = folder_output / "ringkasan_penjualan_toko.csv"
ringkasan_toko.to_csv(file_ringkasan_toko, index=False)
print("Ringkasan penjualan toko tersimpan di:", file_ringkasan_toko)

# TUGAS 4. Data yang tidak terhubung (PRD999)
data_penjualan_baru = """id_transaksi,tanggal,id_toko,id_produk,jumlah,harga_satuan
TRX999,2026-09-23,TK001,PRD999,5,10000"""

file_penjualan_baru = folder_raw / "penjualan_baru.csv"
file_penjualan_baru.write_text(data_penjualan_baru, encoding="utf-8")

df_penjualan_baru = pd.read_csv(file_penjualan_baru)
df_penjualan_baru["total_nilai"] = df_penjualan_baru["jumlah"] * df_penjualan_baru["harga_satuan"]

df_uji_produk = pd.merge(df_penjualan_baru, df_produk, on="id_produk", how="left")

transaksi_tanpa_ref = df_uji_produk[df_uji_produk["nama_produk"].isna()]
print(transaksi_tanpa_ref, end="\n\n")

# nama file sama dengan langkah 14, jadi isinya ketimpa
file_tidak_terhubung_tugas = folder_output / "transaksi_tanpa_referensi_produk.csv"
transaksi_tanpa_ref.to_csv(file_tidak_terhubung_tugas, index=False)
print("Data tanpa referensi tugas tersimpan di:", file_tidak_terhubung_tugas)

# TUGAS 5. Tabel analitis sederhana
tabel_analitis_produk = (
    df_terintegrasi[df_terintegrasi["status_produk"] == "ditemukan"]
    .groupby(["id_produk", "nama_produk", "kategori", "nama_pemasok"], as_index=False)
    .agg(
        total_unit=("jumlah", "sum"),
        total_penjualan=("total_nilai", "sum"),
    )
)
print(tabel_analitis_produk, end="\n\n")

file_tabel_analitis = folder_processed / "tabel_analitis_produk.csv"
tabel_analitis_produk.to_csv(file_tabel_analitis, index=False)
print("Tabel analitis produk tersimpan di:", file_tabel_analitis)

# 18. Memeriksa seluruh artefak
for file in folder_utama.rglob("*"):
    if file.is_file():
        print(file)
