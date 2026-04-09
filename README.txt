================================================================================
  SISTEM ADMIN ALUMNI EVENT & MERCHANDISE E-COMMERCE
  Vendor & Product Approval Gate
  Ujian Mid Test - Rekayasa Perangkat Lunak
  Nicholas Lim (24/543264/PA/23075)
================================================================================

--------------------------------------------------------------------------------
DESKRIPSI APLIKASI
--------------------------------------------------------------------------------
Aplikasi ini adalah sistem administrasi berbasis web untuk mengelola merchandise
alumni UGM. Dibangun menggunakan Python dan Streamlit, aplikasi ini terhubung
langsung ke database MySQL dan menyediakan antarmuka admin untuk:

  - Meninjau dan menyetujui/menolak produk merchandise baru dari penjual
    (Fitur utama: Vendor & Product Approval Gate)
  - Melihat seluruh daftar merchandise beserta statusnya
  - Memantau daftar antrean pesanan lengkap dengan status dan bukti foto
  - Dashboard ringkasan statistik sistem

--------------------------------------------------------------------------------
TEKNOLOGI YANG DIGUNAKAN
--------------------------------------------------------------------------------
  - Bahasa      : Python 3.8+
  - Framework   : Streamlit
  - Database    : MySQL / MariaDB
  - Library     : mysql-connector-python, pandas, Pillow

--------------------------------------------------------------------------------
PERSYARATAN SISTEM
--------------------------------------------------------------------------------
  - Python versi 3.8 atau lebih baru
  - MySQL / MariaDB (lokal)
  - Database "uts" sudah di-import dari file SQL yang disediakan
  - Folder "vouching" berisi file foto bukti pengambilan

--------------------------------------------------------------------------------
INSTALASI DEPENDENSI
--------------------------------------------------------------------------------
Jalankan perintah berikut di terminal / command prompt untuk menginstal
seluruh library yang dibutuhkan:

  pip install streamlit mysql-connector-python pandas Pillow

Atau install satu per satu:

  pip install streamlit
  pip install mysql-connector-python
  pip install pandas
  pip install Pillow

Keterangan masing-masing library:
  - streamlit              : Framework untuk menjalankan aplikasi web Python
  - mysql-connector-python : Koneksi Python ke database MySQL
  - pandas                 : Manipulasi dan tampilan data tabular
  - Pillow                 : Membaca dan menampilkan file gambar (bukti foto)

--------------------------------------------------------------------------------
STRUKTUR FOLDER
--------------------------------------------------------------------------------
Pastikan susunan folder project seperti berikut sebelum menjalankan aplikasi:

  📁 folder_project/
  ├── app.py              <- File utama aplikasi
  ├── README.txt          <- File dokumentasi ini
  └── 📁 vouching/        <- Folder berisi foto bukti pengambilan merchandise
      ├── foto1.jpg
      ├── foto2.png
      └── ... (sesuai data di kolom photo_url tabel merch_order_logs)

PENTING: Folder "vouching" harus berada satu level dengan file app.py.

--------------------------------------------------------------------------------
KONFIGURASI DATABASE
--------------------------------------------------------------------------------
Konfigurasi koneksi database ada di bagian fungsi get_connection() dalam app.py:

  host     : localhost
  port     : 3306
  database : uts
  user     : root
  password : root

Jika konfigurasi database kamu berbeda, sesuaikan nilai-nilai tersebut di
dalam file app.py sebelum menjalankan aplikasi.

--------------------------------------------------------------------------------
CARA MENJALANKAN APLIKASI
--------------------------------------------------------------------------------
1. Buka terminal / command prompt
2. Arahkan ke folder project:

     cd path/ke/folder_project

3. Jalankan aplikasi dengan perintah:

     streamlit run app.py

4. Aplikasi akan otomatis terbuka di browser pada alamat:

     http://localhost:8501

--------------------------------------------------------------------------------
FITUR APLIKASI
--------------------------------------------------------------------------------

[AKTIF - Fungsional Penuh]

  1. Dashboard
     - Menampilkan statistik: Total Produk, Pending, Approved, Rejected
     - Menampilkan tabel Daftar Antrean pesanan lengkap dengan:
       * ID Pesanan
       * Nama Pembeli
       * Barang Yang Dibeli (beserta jumlah)
       * Status Akhir (Completed / Paid / Processing / Unpaid)
       * Bukti Foto (ditampilkan dari folder vouching/)

  2. Persetujuan Produk  <-- FITUR UTAMA MID TEST
     - Menampilkan daftar merchandise berstatus "Pending"
     - Tombol "Setujui" -> mengubah status_approval menjadi 'Approved'
     - Tombol "Tolak"   -> mengubah status_approval menjadi 'Rejected'
     - Halaman otomatis refresh setelah aksi dilakukan
     - Menampilkan detail produk: nama, kategori, harga, stok, penjual, dll.

[DUMMY - Tampilan Saja, Belum Fungsional]

  3. Semua Merchandise   - Placeholder, tombol disabled
  4. Manajemen Vendor    - Placeholder, tombol disabled
  5. Daftar Antrean      - Placeholder, tombol disabled
  6. Laporan & Statistik - Placeholder, tombol disabled
  7. Pengaturan          - Placeholder, tombol disabled

--------------------------------------------------------------------------------
TABEL DATABASE YANG DIGUNAKAN
--------------------------------------------------------------------------------
  - merchandise            : Data produk & status_approval (tabel utama fitur)
  - alumni_users           : Data pengguna (pembeli & penjual)
  - merch_orders           : Data pesanan merchandise
  - merch_order_items      : Detail item per pesanan
  - merch_order_logs       : Log status pesanan & photo_url bukti foto

--------------------------------------------------------------------------------
BUSINESS LOGIC UTAMA (FITUR MID TEST)
--------------------------------------------------------------------------------
Fungsi approveProduct(merch_id):
  UPDATE merchandise SET status_approval = 'Approved' WHERE merch_id = <id>

Fungsi rejectProduct(merch_id):
  UPDATE merchandise SET status_approval = 'Rejected' WHERE merch_id = <id>

Kedua fungsi ini mengubah kolom status_approval di tabel merchandise
dari nilai 'Pending' menjadi 'Approved' atau 'Rejected'.

--------------------------------------------------------------------------------
TROUBLESHOOTING
--------------------------------------------------------------------------------
Masalah                  | Solusi
------------------------ | ------------------------------------------------------
Gagal koneksi database   | Pastikan MySQL aktif dan konfigurasi di app.py benar
Foto tidak muncul        | Pastikan folder "vouching/" ada di folder yang sama
                         | dengan app.py dan nama file sesuai dengan photo_url
ModuleNotFoundError      | Jalankan: pip install <nama_library>
Port sudah digunakan     | Jalankan: streamlit run app.py --server.port 8502
Halaman tidak ter-update | Klik tombol refresh di browser atau tekan R di terminal

--------------------------------------------------------------------------------
INFORMASI
--------------------------------------------------------------------------------
  Mata Kuliah  : Rekayasa Perangkat Lunak
  Tugas        : Mid Test (UTS)
  Fitur        : Vendor & Product Approval Gate
  Database     : MySQL - schema "uts"
================================================================================