# EduPath

Aplikasi analitik pembelajaran Informatika untuk satu operator. Data dan katalog disimpan lokal di SQLite. Guru dapat menelusuri alasan pemilihan materi sampai ke evaluasi siswa.

## Menjalankan pada Windows

Pada komputer ini, klik dua kali **Jalankan EduPath.cmd**. Peluncur membuka aplikasi di peramban dan mencetak alamat lokal. Untuk mode lokal secara langsung gunakan `py -3.10 EduPath_Satya_Irvani_Rasya.py`. Mode ini memakai Flask 3.1.2, Pandas 2.3.2 dan NumPy 2.2.6. Pada komputer baru, pasang dependensinya dengan `py -3.10 -m pip install -r requirements-local.txt`.

Untuk antarmuka Streamlit pada Python 3.11, dari direktori proyek gunakan PowerShell.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run EduPath_Satya_Irvani_Rasya.py --server.address 127.0.0.1
```

Buka alamat lokal yang dicetak di terminal. Gunakan Ctrl+C untuk menghentikan server. Instalasi awal memerlukan akses ke paket atau direktori wheel lokal kompatibel. Setelah terpasang, aplikasi berjalan secara lokal. Di Linux gunakan python3.11 dan interpreter .venv/bin/python.

## Alur penggunaan

1. Buka **Manajemen Data**. Master siswa, topik, dan materi sudah tersedia. Muat dataset contoh untuk menambahkan 540 evaluasi simulasi.
2. Untuk data sendiri, daftarkan siswa dan gunakan template pada tab **Upload Dataset**. Periksa pratinjau, unduh kesalahan jika ada, lalu konfirmasi penyimpanan.
3. Gunakan **Input Manual** untuk menambah satu hasil evaluasi.
4. Pilih kelas, siswa, dan tanggal di **Dashboard Analytics**. Buka **Analisis Siswa** untuk tabel penguasaan atau **Analisis Kelas** untuk perbandingan topik.
5. **Rekomendasi Pembelajaran** menunjukkan aktivitas, bukti dan prasyarat. Detail bahan belajar tersedia di katalog.
6. Di **Ekspor dan Laporan**, terapkan filter sebelum mengunduh CSV atau laporan PDF lengkap. PDF memuat logo UNJ, identitas filter, ringkasan, penguasaan, rekomendasi, riwayat, metode perhitungan, dan nomor halaman. Tombol benchmark mengukur normalisasi dan agregasi pada mesin pengguna.

## Pemeriksaan

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m edupath.demo_data
```

Perintah kedua menulis ulang empat CSV simulasi di folder data. Database runtime terpisah dan diinisialisasi dari katalog dalam modul demo_data. Cadangkan data/edupath.db saat aplikasi berhenti bila diperlukan.

Struktur data, keputusan implementasi, dan skenario demonstrasi tersedia di laporan PDF dan Word. [Spesifikasi proyek](SDD_EduPath.md) dan [hasil pengujian](TEST_REPORT.md) menjadi rujukan teknis. Implementasi dibuat dengan bantuan AI sesuai permintaan pengguna.
