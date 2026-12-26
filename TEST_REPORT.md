# Hasil verifikasi EduPath

Pengujian lokal tanggal 26 Desember 2026. Seluruh operasi pengujian repository memakai database sementara.

| Lingkungan dan perintah                                                                          | Hasil aktual                                                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python 3.11.9 dalam .venv, `python -m unittest -v tests.test_repository`                         | 7 lulus. Mencakup skema, data demo, reset selektif, persistensi, impor template sumber, input keliru, duplikat, konflik, dan rollback ketika SQL gagal.                                                                                                   |
| Python 3.11.9, `python -m compileall -q EduPath_Satya_Irvani_Rasya.py edupath tests`             | Kompilasi sumber berhasil.                                                                                                                                                                                                                                |
| Python 3.10.11, `py -3.10 -m unittest discover -s tests -v`                                      | 13 lulus dan 1 dilewati dalam 1,390 detik. Termasuk enam tes domain untuk contoh manual SDD, batas kategori, rerata kelas, data kosong, prasyarat transitif, siklus, fallback, pengurutan, rentang tanggal dan ekspor. Tes navigasi memerlukan Streamlit. |
| Python 3.13.3, unittest discover                                                                 | Enam tes domain lulus. Tujuh tes repository gagal pada akses direktori sementara Windows di lingkungan ini.                                                                                                                                               |
| Python 3.11.9, `python -m pytest -q` dan `python -m streamlit run EduPath_Satya_Irvani_Rasya.py` | Kedua modul belum tersedia. Instalasi menyeluruh terhalang koneksi proksi ke indeks paket, dan cache lokal tidak menyediakan seluruh wheel yang dibutuhkan.                                                                                               |

## Benchmark aktual

Windows 11 build 26300 AMD64, Python 3.13.3, Pandas 3.0.1. Benchmark alternatif ini mengukur waktu normalisasi dan agregasi dalam memori. Durasi mencakup penyusunan pasangan siswa dan topik. Pembuatan data, serialisasi CSV, database dan render dashboard berada di luar interval ukur.

|   Baris | Byte CSV | Uji 1 (ms) | Uji 2 (ms) | Uji 3 (ms) | Median (ms) |
| ------: | -------: | ---------: | ---------: | ---------: | ----------: |
|     540 |    18295 |     56,848 |     61,475 |     20,341 |      56,848 |
|  10.000 |   348604 |     15,571 |     28,149 |     24,937 |      24,937 |
| 100.000 |  3585436 |     45,455 |     40,581 |     45,194 |      45,194 |

## Verifikasi yang masih diperlukan

Setelah seluruh dependensi tersedia di Python 3.11, jalankan pytest dan smoke test semua halaman. Periksa unggahan melalui browser, unduhan aktual, layar sempit, navigasi keyboard, latensi dashboard, dan rekam demonstrasi pada mesin pengguna.

## Verifikasi mode lokal, 26 Desember 2026

Python 3.10.11, Flask 3.1.2, Pandas 2.3.2, NumPy 2.2.6. Perintah `py -3.10 -m unittest discover -s tests -v` menjalankan 16 tes: 15 lulus dan 1 khusus Streamlit dilewati. Sepuluh rute diuji sebelum dan setelah demo. Input manual, preview dan commit CSV, hasil 65, unduhan sesuai filter serta reset lolos. Server lokal menjawab HTTP 200 untuk dashboard. Tiga tangkapan halaman dari database demonstrasi terpisah tersedia di docs/bukti.
