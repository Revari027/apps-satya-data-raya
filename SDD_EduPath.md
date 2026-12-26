# Software Design Document (SDD)

## EduPath — Personalized Learning Recommendation System

| Metadata                    | Nilai                                           |
| --------------------------- | ----------------------------------------------- |
| Versi                       | 1.0 — rancangan implementasi                    |
| Mata kuliah                 | Data Raya dan Pemprograman                      |
| Institusi                   | Universitas Negeri Jakarta                      |
| Dosen                       | Dr. Dina Rahmi Darman M.Pd.                     |
| Nama mahasiswa              | Satya Irvani Rasya                              |
| NIM                         | [Isi sendiri]                                   |
| Program studi               | Pendidikan Teknik Informatika dan Komputer      |
| Bahasa aplikasi dan laporan | Indonesia                                       |
| Status                      | Spesifikasi, belum diimplementasikan atau diuji |

## 0. Kontrak kerja untuk Codex

Dokumen ini adalah rancangan pembelajaran, bukan bukti bahwa program telah dibuat. Petunjuk UAS menyatakan proyek individu dan sebisa mungkin jangan menggunakan AI. Gunakan Codex terutama untuk menjelaskan konsep, meninjau kode yang ditulis mahasiswa, memberi petunjuk debugging dan memeriksa pengujian. Mahasiswa harus mengimplementasikan, memahami dan mendemonstrasikan program sendiri; jangan membuat bukti kepengarangan, screenshot, hasil pengujian atau video palsu. Jika penggunaan AI lebih luas diperlukan, konfirmasi kepada dosen terlebih dahulu.

- Baca seluruh SDD sebelum memberi saran. Periksa repository yang ada sebelum mengubah file.
- Kerjakan satu milestone pada satu waktu dengan persetujuan mahasiswa; jelaskan alasan setiap perubahan dan konsep Python yang digunakan.
- Pertahankan satu entry point Python yang sesuai format UAS. Jangan menambah layanan eksternal tanpa persetujuan.
- Gunakan Bahasa Indonesia untuk UI, pesan kesalahan, README dan dokumentasi; nama fungsi dan variabel boleh berbahasa Inggris.
- Jangan mengklaim tes lulus tanpa menjalankan tes. Catat perintah, hasil aktual, keterbatasan dan pekerjaan tersisa.
- Jika spesifikasi bertentangan dengan soal UAS, prioritaskan soal UAS dan minta konfirmasi.

## 1. Dasar persyaratan dan ruang lingkup

Sumber utama: `UAS Data Raya dan Pemprograman 19 Desember 2026.pdf`, halaman 1–2. UAS take home 10 hari, tanggal 19 Desember 2026. Tema pilihan nomor 2: rekomendasi materi berdasarkan hasil evaluasi atau tingkat pemahaman siswa. Python diperbolehkan, bukan diwajibkan. Minimal tiga fitur utama, data simulasi atau data nyata yang sah, keluaran informasi/analisis/tabel/grafik/rekomendasi, serta dokumentasi proses dan hasil. Jawaban berbahasa Indonesia, cover nama dan NIM, pengumpulan melalui Google Form kelas.

Keputusan rancangan tambahan (bukan ketentuan dosen): aplikasi lokal Streamlit, materi Informatika dasar tingkat SMK/SMA, SQLite, algoritma berbasis aturan, ambang penguasaan 75 dan 90, dataset sintetis. Seluruh keputusan ini dapat ditinjau mahasiswa.

### 1.1 Masalah

Nilai agregat tidak selalu menunjukkan topik yang belum dipahami siswa. Guru perlu memeriksa hasil evaluasi per materi secara manual; siswa tidak selalu mengetahui materi yang harus dipelajari terlebih dahulu. EduPath mengubah catatan evaluasi menjadi profil penguasaan dan rencana belajar yang dapat dijelaskan. Ini adalah hipotesis masalah desain, bukan hasil survei sekolah.

### 1.2 Tujuan dan indikator keberhasilan

- Mengimpor dan memvalidasi data evaluasi secara konsisten.
- Menghitung penguasaan per siswa dan topik secara benar.
- Menghasilkan rekomendasi yang berubah ketika nilai berubah dan menyertakan alasan.
- Menampilkan tabel, grafik, dan ringkasan yang mudah dibaca.
- Dapat dijalankan lokal tanpa akun cloud atau API AI.
- Tidak mengklaim peningkatan hasil belajar aktual tanpa studi empiris.

### 1.3 Pengguna

Guru/operator: mengelola dataset, memilih siswa, melihat analisis kelas dan rekomendasi. Siswa: membaca profil dan rencana belajar melalui sesi demonstrasi operator. MVP adalah aplikasi lokal satu operator; tidak menyediakan portal siswa publik atau autentikasi multiuser. Jangan menganggap pilihan peran di UI sebagai kontrol akses.

### 1.4 Batasan

Tidak mencakup LMS lengkap, chatbot, prediksi kelulusan, diagnosis kemampuan psikologis, scraping, microservices, pembayaran, atau sistem terdistribusi. Tidak menggunakan nilai untuk keputusan berisiko tinggi. Rekomendasi adalah saran belajar, bukan keputusan akademik otomatis.

## 2. Kebutuhan fungsional

| ID   | Fitur                 | Prioritas | Kriteria penerimaan                                                  |
| ---- | --------------------- | --------- | -------------------------------------------------------------------- |
| FR01 | Dataset demo          | Wajib     | Data sintetis deterministik dapat dimuat ulang tanpa duplikasi       |
| FR02 | Impor CSV             | Wajib     | Preview, validasi, laporan baris salah, konfirmasi sebelum simpan    |
| FR03 | Input evaluasi manual | Wajib     | Siswa, topik, tanggal, skor dan skor maksimum tervalidasi            |
| FR04 | Analisis hasil        | Wajib     | Rata-rata, jumlah evaluasi, status penguasaan per topik              |
| FR05 | Rekomendasi personal  | Wajib     | Materi, prioritas, alasan, aktivitas, target dan durasi              |
| FR06 | Dashboard             | Wajib     | KPI, grafik per topik, tren tanggal dan tabel detail                 |
| FR07 | Filter                | Wajib     | Siswa, kelas dan rentang tanggal memengaruhi seluruh hasil terkait   |
| FR08 | Ekspor                | Wajib     | CSV analisis dan rekomendasi sesuai filter                           |
| FR09 | Katalog materi        | Wajib     | Materi lokal tersedia untuk seluruh topik dan tingkat                |
| FR10 | Evaluasi ulang        | Wajib     | Data baru menghasilkan perhitungan ulang tanpa nilai lama tertinggal |
| FR11 | Analisis kelas        | Tambahan  | Rata-rata penguasaan per topik dan jumlah siswa yang memiliki data   |
| FR12 | Benchmark data        | Tambahan  | Pengukuran waktu dan ukuran dataset aktual, tanpa klaim palsu        |
| FR13 | Hapus data demo       | Tambahan  | Konfirmasi eksplisit dan transaksi aman                              |

Tiga fitur inti untuk UAS: pengelolaan data, analisis hasil belajar, rekomendasi pembelajaran. Dashboard dan ekspor merupakan keluaran pendukung.

## 3. Arsitektur

```mermaid
flowchart TD
 A[CSV atau input manual] --> B[Validasi dan normalisasi]
 B --> C[(SQLite)]
 C --> D[Analisis Pandas]
 D --> E[Recommendation engine]
 F[Katalog materi] --> E
 D --> G[Dashboard Plotly]
 E --> H[Rencana belajar dan ekspor CSV]
```

Arsitektur modular monolith: UI tidak menghitung skor sendiri; fungsi domain murni menangani analisis dan rekomendasi; repository mengelola SQL. Gunakan parameter SQL, transaksi, foreign keys aktif, dan path relatif terhadap root proyek. Tidak ada kebutuhan REST API untuk MVP.

### 3.1 Stack

Python 3.11 atau 3.12, Streamlit, Pandas, NumPy, Plotly, SQLite bawaan Python, pytest. Gunakan `requirements.txt` dengan versi yang benar-benar diuji pada lingkungan mahasiswa. Jangan mengarang versi hasil instalasi. Tidak memerlukan Node.js, Docker atau koneksi internet saat runtime setelah dependensi tersedia.

### 3.2 Struktur proyek

```text
edupath/
  EduPath_Satya_Irvani_Rasya.py        # entry point; sesuaikan nama mahasiswa
  README.md
  SDD.md
  requirements.txt
  .gitignore
  edupath/
    __init__.py
    config.py
    db.py
    validation.py
    analytics.py
    recommender.py
    demo_data.py
    views.py
    export.py
  data/
    students.csv
    topics.csv
    materials.csv
    evaluations.csv
  tests/
    test_validation.py
    test_analytics.py
    test_recommender.py
    test_db.py
  docs/
    development-log.md
    test-results.md
    screenshots/
```

Database runtime `data/edupath.db` tidak perlu masuk Git. Sertakan semua modul dan data yang diperlukan dalam folder pengumpulan, bukan hanya entry point. Hindari nama modul yang bertabrakan dengan library seperti `streamlit.py`.

## 4. Model data

| Entitas     | Kolom                                                                                                          | Aturan                                                         |
| ----------- | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| students    | student_id TEXT PK, display_name TEXT, class_name TEXT                                                         | ID unik; nama sintetis                                         |
| topics      | topic_id TEXT PK, title TEXT, subject TEXT, prerequisite_id TEXT nullable                                      | FK ke topics; tanpa siklus                                     |
| evaluations | evaluation_id TEXT PK, student_id TEXT FK, topic_id TEXT FK, evaluated_on TEXT, score REAL, max_score REAL     | tanggal ISO YYYY-MM-DD, 0 <= score <= max_score, max_score > 0 |
| materials   | material_id TEXT PK, topic_id TEXT FK, level TEXT, title TEXT, content TEXT, duration_min INTEGER, source TEXT | level remedial/practice/enrichment; durasi positif             |

Indeks evaluations(student_id, topic_id, evaluated_on). Jangan simpan rekomendasi sebagai sumber kebenaran; hitung dari evaluasi dan katalog. Tidak menghapus master yang masih direferensikan. Gunakan `PRAGMA foreign_keys=ON` pada setiap koneksi.

### 4.1 Kontrak CSV

```csv
 evaluation_id,student_id,topic_id,evaluated_on,score,max_score
 E001,S001,T01,2026-12-01,6,10
 E002,S001,T01,2026-12-08,70,100
 E003,S001,T02,2026-12-08,8,10
```

Hilangkan spasi awal pada contoh ketika membuat file. Encoding UTF-8 (boleh BOM), delimiter koma, header wajib tepat, ID diperlakukan string agar nol awal tidak hilang. Maksimum impor MVP 10 MB dan 100.000 baris; batas ini merupakan keputusan desain. Tolak skor NaN/Infinity, tanggal tidak valid atau masa depan, ID kosong, FK tidak dikenal, skor negatif, maksimum nol, skor melebihi maksimum, header duplikat. Laporkan nomor baris dan sebab. ID identik dengan isi identik boleh dilewati dengan ringkasan; ID sama dengan isi berbeda adalah konflik. Tidak ada penulisan parsial jika ada baris invalid. Preview minimal 10 baris dan ringkasan validasi sebelum commit.

### 4.2 Data simulasi

Gunakan seed 42, 30 siswa anonim S001–S030, 2 kelas, 6 topik, 3 evaluasi per siswa per topik = 540 baris. Tanggal tetap dalam Desember 2026; variasikan skor secara masuk akal. Jangan gunakan identitas siswa nyata. Beri label jelas `DATA SIMULASI` di UI dan ekspor. Buat dataset kecil khusus tes untuk kasus nilai batas dan data kosong. Materi dibuat sendiri secara ringkas atau memakai sumber sah yang dicatat; jangan mengarang URL.

| ID  | Topik                    | Prasyarat |
| --- | ------------------------ | --------- |
| T01 | Algoritma dan pseudocode | —         |
| T02 | Variabel dan tipe data   | —         |
| T03 | Percabangan              | T02       |
| T04 | Perulangan               | T03       |
| T05 | Fungsi                   | T04       |
| T06 | List dan pengolahan data | T04       |

Katalog minimal 18 materi (3 tingkat x 6 topik). Setiap materi berisi tujuan, penjelasan pendek, contoh, satu latihan dan kriteria keberhasilan; durasi 10–30 menit. Contoh T04 remedial: menelusuri nilai counter pada loop sederhana; practice: menjumlahkan nilai dalam list; enrichment: membandingkan dua solusi iterasi. Mahasiswa menulis isi materi sendiri dan mencatat referensi.

## 5. Pipeline pengolahan dan konsep Data Raya

1. Ingestion: baca CSV atau input manual.
2. Validation: cek schema, nilai, FK dan duplikasi.
3. Storage: simpan transaksi ke SQLite.
4. Processing: normalisasi nilai, filter, groupby siswa/topik, agregasi.
5. Analytics: penguasaan, distribusi status, tren, cakupan data.
6. Recommendation: pemetaan tingkat, urutan prioritas dan materi.
7. Presentation: dashboard, tabel dan ekspor.

Penerapan 5V secara konseptual: Volume (uji dataset lebih besar), Velocity (evaluasi baru memicu hitung ulang, bukan streaming real-time), Variety (CSV dan form dengan schema seragam; variasi terbatas), Veracity (validasi dan provenance), Value (rekomendasi yang dapat ditindaklanjuti). Dataset 540 baris bukan Big Data dalam arti skala industri. Proyek mendemonstrasikan prinsip pengolahan data; jangan mengklaim arsitektur terdistribusi. Benchmark opsional 10.000 dan 100.000 baris sintetis menggunakan `time.perf_counter`, tiga pengulangan, median waktu, spesifikasi mesin dan ukuran file. Jangan menyajikan target sebagai hasil aktual.

## 6. Algoritma analisis

### 6.1 Normalisasi

`normalized_score = 100 * score / max_score`. Gunakan float tanpa pembulatan selama kalkulasi; tampilkan 1–2 desimal. Filter tanggal inklusif sebelum agregasi. Setiap evaluasi memiliki bobot sama setelah normalisasi.

### 6.2 Penguasaan per topik

`mastery = mean(normalized_score)` untuk seluruh evaluasi valid siswa pada topik dalam rentang tanggal. Jika tidak ada evaluasi, mastery = null, status = Belum dievaluasi. Jangan mengganti null dengan 0.

| Kondisi              | Status           | Materi                             |
| -------------------- | ---------------- | ---------------------------------- |
| 0 <= mastery < 75    | Perlu penguatan  | remedial                           |
| 75 <= mastery < 90   | Cukup menguasai  | practice                           |
| 90 <= mastery <= 100 | Menguasai        | enrichment                         |
| null                 | Belum dievaluasi | asesmen diagnostik, bukan remedial |

Ambang merupakan asumsi proyek yang dapat diubah pada config; bukan KKM resmi sekolah. Jika jumlah evaluasi < 2, beri label bukti terbatas. Nilai keseluruhan siswa = rata-rata mastery topik yang memiliki data (bobot topik sama). Tampilkan cakupan `topik dinilai / total topik`. Ketuntasan = jumlah topik dengan mastery >= 75 dibagi jumlah topik yang dinilai; jika penyebut nol, tampilkan N/A.

### 6.3 Tren

Kelompokkan evaluasi berdasarkan tanggal dan hitung rata-rata skor normalisasi untuk filter aktif. Grafik menunjukkan rerata evaluasi harian, bukan mastery kumulatif. Jika hanya satu tanggal, tampilkan titik; jika kosong, tampilkan empty state. Analisis kelas menghitung rata-rata mastery antar siswa yang dinilai per topik, bukan menggabungkan semua evaluasi sehingga siswa yang lebih sering diuji tidak mendominasi.

## 7. Recommendation engine

Metode explainable rule-based dengan skor prioritas berbobot. Tidak memerlukan training model, collaborative filtering atau LLM. Gunakan hasil evaluasi sebagai sinyal konten; jangan menyebut algoritma sebagai machine learning terlatih.

### 7.1 Skor prioritas

Untuk topik yang memiliki data:

- `gap = 100 - mastery`
- `dependency = 100` jika topik merupakan prasyarat langsung dari minimal satu topik katalog, selain itu 0.
- `priority = 0.8 * gap + 0.2 * dependency`

Bobot 80/20 adalah heuristik rancangan, bukan hasil optimasi empiris. Urutkan terlebih dahulu berdasarkan status (remedial, practice, enrichment), lalu priority menurun, lalu topic_id menaik untuk tie-break. Topik belum dievaluasi ditampilkan dalam panel asesmen terpisah tanpa priority numerik. Jika prasyarat belum dikuasai (<75) atau belum dievaluasi, tandai materi lanjutan sebagai tertunda dan arahkan ke prasyarat; jangan menyatakan siswa gagal jika data belum tersedia. Terapkan pemeriksaan rantai prasyarat secara transitif. Tolak siklus pada katalog.

### 7.2 Pemilihan materi

Pilih materi sesuai topic_id dan level. Jika ada beberapa materi, urutkan material_id dan ambil pertama untuk determinisme. Jika tidak ada, tampilkan `Materi belum tersedia` dan tetap tampilkan alasan analisis. Tampilkan maksimal tiga rekomendasi aktif pada ringkasan, seluruh rekomendasi pada tabel. Jangan mengisi tiga kartu dengan materi yang tertunda. Rekomendasi mencakup ID siswa, topik, mastery, jumlah evaluasi, status, priority, material_id, judul, aktivitas, durasi, target dan alasan.

### 7.3 Contoh perhitungan manual

S001 pada T01 memiliki 6/10 dan 70/100: nilai normalisasi 60 dan 70; mastery 65; status remedial; gap 35; dependency 0; priority 28. S001 pada T02 memiliki 8/10: mastery 80; status practice; gap 20; dependency 100; priority 36. T01 tetap ditampilkan sebelum T02 karena kategori remedial didahulukan. T02 diberi label bukti terbatas. Jika evaluasi T01 berikutnya 100/100, mastery menjadi 76,67 dan status berubah menjadi practice. Ini contoh sintetis, bukan hasil eksekusi aplikasi.

### 7.4 Pseudocode

```text
validate catalog and prerequisite graph
filter evaluations by student and date
normalize scores and aggregate by topic
for each topic in catalog:
    if no evaluation: emit diagnostic item; continue
    classify mastery using thresholds
    calculate priority
    inspect prerequisite chain
    select matching material or mark missing
    create recommendation with evidence and reason
sort by status, descending priority, topic_id
separate active, deferred, and diagnostic items
return results
```

## 8. Kontrak modul dan state

| Fungsi                  | Input                               | Output                              |
| ----------------------- | ----------------------------------- | ----------------------------------- |
| validate_evaluations    | DataFrame, master IDs, existing IDs | clean rows, errors, duplicate count |
| save_evaluations        | validated rows, connection          | inserted/skipped count; atomic      |
| load_evaluations        | connection, filters                 | DataFrame dengan schema tetap       |
| normalize_scores        | valid DataFrame                     | salinan dengan normalized_score     |
| calculate_mastery       | normalized DataFrame, topic catalog | satu baris per siswa/topik relevan  |
| calculate_class_summary | mastery DataFrame                   | agregat topik dan coverage          |
| classify_mastery        | float atau null                     | status dan level                    |
| recommend               | mastery, topics, materials          | active, deferred, diagnostic        |
| export_csv              | result DataFrame                    | bytes UTF-8                         |

Gunakan fungsi murni untuk domain dan type hints. DataFrame kosong tetap memiliki kolom yang diperlukan. UI memakai session_state untuk filter dan status preview; jangan menyimpan koneksi SQLite global yang tidak aman lintas thread. Setelah commit, muat ulang data dan invalidasi cache terkait. Jangan cache data pribadi lintas pengguna. Ekspor string yang berpotensi menjadi formula spreadsheet (awalan =, +, -, @, tab, CR) dengan perlindungan yang sesuai; nilai numerik tetap numerik.

## 9. Desain antarmuka

### 9.1 Navigasi

Sidebar: Ringkasan, Data Evaluasi, Analisis Pembelajaran, Rekomendasi, Katalog Materi, Tentang Proyek. Header menunjukkan nama aplikasi dan label dataset. Filter kelas/siswa/tanggal pada halaman analisis; pilihan siswa hanya dari kelas aktif. Jika filter berubah dan siswa tidak tersedia, reset pilihan secara jelas.

### 9.2 Wireframe ringkasan

```text
+----------------+------------------------------------------------+
| EduPath        | Ringkasan pembelajaran          DATA SIMULASI  |
| Ringkasan      | [Kelas] [Siswa] [Rentang tanggal]               |
| Data Evaluasi  | [Rata-rata] [Ketuntasan] [Cakupan] [Evaluasi]  |
| Analisis       | Grafik penguasaan topik | Tren evaluasi        |
| Rekomendasi    | Prioritas belajar: topik, alasan, aktivitas    |
| Katalog        | Tabel detail                     [Unduh CSV]  |
+----------------+------------------------------------------------+
```

### 9.3 Halaman

- Ringkasan: KPI sesuai filter, grafik bar penguasaan dengan garis ambang 75, tren, rekomendasi ringkas. Pada mode kelas, tampilkan agregat kelas dan minta pilih siswa untuk rekomendasi personal.
- Data Evaluasi: tab demo, impor, input manual, riwayat. Preview, validasi dan konfirmasi terpisah. Tampilkan jumlah valid/invalid/duplikat.
- Analisis: tabel topik, nilai, jumlah evaluasi, status, coverage; grafik bar dan line dengan sumbu 0–100, label Indonesia, hover detail.
- Rekomendasi: kartu materi prioritas, alasan numerik, aktivitas, durasi, target; panel materi tertunda dan asesmen diagnostik. Ekspor tabel lengkap.
- Katalog: filter topik/level, isi materi, sumber dan durasi.
- Tentang: tujuan, metode, asumsi, keterbatasan, identitas mahasiswa yang diisi sendiri.

### 9.4 Design system

Nuansa dashboard pendidikan profesional, bukan landing page generik. Latar #F8FAFC, surface #FFFFFF, teks #0F172A, primary #2563EB, border #E2E8F0. Status remedial #B91C1C, practice #92400E, enrichment #166534; selalu sertakan teks, jangan mengandalkan warna. Gunakan font sistem sans-serif, ukuran isi 14–16 px, judul 24–32 px, spacing kelipatan 4/8 px. Hindari gradient berlebihan, glassmorphism, emoji dekoratif dan kartu bertumpuk. Gunakan komponen native Streamlit, tema config dan CSS minimal; hindari selektor internal rapuh. Pada layar sempit, gunakan susunan vertikal dan tabel yang dapat digulir. Pastikan label input, kontras, navigasi keyboard, pesan error yang jelas dan grafik dengan alternatif tabel.

### 9.5 State UI

Loading: spinner saat impor/analisis; success: jumlah data tersimpan; error: alasan dan tindakan perbaikan tanpa traceback sensitif; empty: ajakan muat demo atau perluas filter; data parsial: cakupan dan bukti terbatas; missing material: informasi katalog belum tersedia. Jangan menampilkan KPI nol untuk data yang tidak ada.

## 10. Nonfunctional requirements

- NFR01: berjalan lokal pada Windows/Linux dengan Python dan dependensi terpasang.
- NFR02: target respons dashboard <2 detik untuk dataset demo pada laptop pengembang; ukur dan laporkan aktual, bukan jaminan.
- NFR03: input invalid tidak merusak database; transaksi rollback jika gagal.
- NFR04: tidak mengirim data ke layanan eksternal; jalankan pada localhost; nonaktifkan telemetry Streamlit melalui config bila tersedia.
- NFR05: gunakan data sintetis; data nyata hanya jika sah, minim identitas, dengan persetujuan yang diperlukan.
- NFR06: reproducible seed, README, dependensi tercatat, unit tests.
- NFR07: jangan menyimpan password, token, NIM atau data nyata dalam repo publik. Identitas akademik di cover/video sesuai kebutuhan UAS.
- NFR08: hindari `unsafe_allow_html` untuk input pengguna, SQL string interpolation, dan file upload tanpa batas. Aplikasi lokal bukan layanan siap produksi.

## 11. Rencana pengujian

| ID  | Skenario                                | Ekspektasi                       |
| --- | --------------------------------------- | -------------------------------- |
| T01 | 6/10 dan 70/100                         | mastery 65                       |
| T02 | mastery 74.99, 75, 89.99, 90, 100       | kategori sesuai batas            |
| T03 | skor 0 dengan maksimum 10               | valid, mastery 0                 |
| T04 | maksimum 0, negatif, NaN, Infinity      | ditolak                          |
| T05 | skor > maksimum                         | ditolak                          |
| T06 | tanggal invalid/masa depan              | ditolak                          |
| T07 | FK tidak dikenal                        | ditolak                          |
| T08 | ID sama, isi sama                       | skip tanpa duplikasi             |
| T09 | ID sama, isi berbeda                    | konflik, tidak commit            |
| T10 | batch valid dan invalid                 | tidak ada insert parsial         |
| T11 | tidak ada evaluasi                      | null dan diagnostik              |
| T12 | satu evaluasi                           | label bukti terbatas             |
| T13 | prasyarat <75 atau null                 | materi lanjutan tertunda         |
| T14 | siklus prasyarat                        | katalog ditolak                  |
| T15 | katalog materi kosong                   | fallback informatif              |
| T16 | prioritas sama                          | urutan topic_id stabil           |
| T17 | tambah evaluasi 100 pada contoh         | mastery 76.67, practice          |
| T18 | filter tanggal inklusif                 | hasil sesuai batas tanggal       |
| T19 | ekspor hasil filter                     | baris sesuai tampilan            |
| T20 | restart aplikasi                        | data tersimpan                   |
| T21 | demo dimuat dua kali                    | tetap 540 evaluasi               |
| T22 | kelas dengan frekuensi evaluasi berbeda | rata-rata antar mastery siswa    |
| T23 | formula pada teks ekspor                | tidak dieksekusi sebagai formula |
| T24 | layar sempit dan data kosong            | UI terbaca, tanpa crash          |

Unit test domain tanpa UI; integration test SQLite temporary database; smoke test jalankan Streamlit dan buka halaman secara manual. Catat expected, actual, pass/fail, tanggal, bukti dan perbaikan. Semua status awal `Not run`. Jangan membuat screenshot hasil sebelum program berjalan.

## 12. Instalasi dan demonstrasi

Rencana perintah (validasi setelah implementasi):

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m streamlit run EduPath_Satya_Irvani_Rasya.py --server.address 127.0.0.1
```

Buka URL lokal yang dicetak Streamlit (biasanya http://localhost:8501). README harus menjelaskan cara memuat demo, mengimpor CSV, memasukkan evaluasi, membaca rekomendasi, mengekspor, dan menghentikan server dengan Ctrl+C. Jika PowerShell menolak aktivasi, gunakan interpreter `.venv\Scripts\python.exe` langsung tanpa mengubah kebijakan keamanan sistem.

Skenario demo: buka aplikasi dari terminal, muat demo, tunjukkan data dan validasi, pilih siswa, jelaskan perhitungan satu topik, tampilkan rekomendasi, tambahkan evaluasi baru, bandingkan hasil sebelum/sesudah, ekspor CSV, tunjukkan kode yang ditulis dan identitas mahasiswa. Video direkam sendiri tanpa edit sesuai UAS. Jangan menggunakan video sintetis atau bukti palsu.

## 13. Milestone implementasi

| Tahap | Pekerjaan mahasiswa                    | Gate                                |
| ----- | -------------------------------------- | ----------------------------------- |
| M1    | Setup repo, schema, katalog, data demo | dataset dan schema tervalidasi      |
| M2    | Validasi, repository, impor/manual     | transaksi dan tes input lulus       |
| M3    | Analisis, status, tren                 | hitungan manual cocok               |
| M4    | Recommendation engine                  | aturan, prasyarat, fallback lulus   |
| M5    | UI dan grafik                          | alur end-to-end berjalan            |
| M6    | Ekspor, pengujian, perbaikan           | hasil tes aktual tercatat           |
| M7    | README, laporan, screenshot, video     | mahasiswa dapat menjelaskan program |

Prioritaskan M1–M5 dan dokumentasi wajib sebelum fitur tambahan. Jadwal aktual disesuaikan dengan sisa waktu pengumpulan; dokumen soal hanya menyatakan 10 hari, bukan jam penutupan Google Form.

## 14. Sistematika laporan akhir sesuai soal

1. Halaman Judul: judul, nama, NIM, mata kuliah, dosen, prodi, universitas.
2. Identifikasi Permasalahan: masalah pendidikan dan dasar pemilihan tema; bedakan asumsi dari observasi nyata.
3. Solusi yang Ditawarkan: rekomendasi personal berbasis hasil evaluasi.
4. Rencana Program: konsep, teknologi, sumber data, fitur, diagram.
5. Deskripsi Program: fungsi, manfaat, sasaran, cara kerja dan algoritma.
6. Cara Program Dijalankan: langkah yang benar-benar diuji.
7. Kode Program: lampirkan kode aktual dan jelaskan bagian penting dengan bahasa sendiri.
8. Screenshot Hasil Program: input, proses pengolahan/validasi, grafik, rekomendasi, perubahan hasil dan ekspor; gunakan tangkapan layar aktual.
9. Link Program dan Dokumentasi: Google Drive berisi `EduPath_Satya_Irvani_Rasya.py` (sesuaikan nama), seluruh modul/data/dependensi, serta video asli tanpa edit dengan bukti identitas/kepengarangan. Pastikan dosen dapat mengakses tautan. Jangan mengarang tautan.
10. Daftar Pustaka: sumber yang benar-benar dibaca dan digunakan.

Pengumpulan melalui Google Form kelas. SDD bukan pengganti laporan akhir atau kode program.

### 14.1 Matriks keterlacakan UAS

| Ketentuan sumber                     | Implementasi / bukti                     |
| ------------------------------------ | ---------------------------------------- |
| Tema rekomendasi, hal. 1 B.2         | FR04–FR05, algoritma dan demo            |
| Proyek individu, hal. 1 D.1          | log pengembangan dan demonstrasi sendiri |
| Python diperbolehkan, D.2            | entry point Python                       |
| Data sah/simulasi, D.3               | dataset sintetis dan provenance          |
| Program berjalan, D.4                | smoke test dan video                     |
| Minimal tiga fitur, D.5              | FR02/03, FR04, FR05                      |
| Keluaran, D.6                        | grafik, tabel, rekomendasi, ekspor       |
| Dokumentasi, D.7                     | README, log, laporan, screenshot         |
| Sistematika laporan, hal. 2 E.1–10   | bagian 14 dan checklist                  |
| Bahasa, cover, Google Form, minim AI | bagian 0, 1, 14                          |

## 15. Referensi awal untuk dipelajari

- Dokumen UAS Data Raya dan Pemprograman, UNJ, 19 Desember 2026 (sumber persyaratan).
- Python documentation: https://docs.python.org/3/
- Pandas user guide: https://pandas.pydata.org/docs/user_guide/
- Streamlit documentation: https://docs.streamlit.io/
- Plotly Python documentation: https://plotly.com/python/
- SQLite documentation: https://www.sqlite.org/docs.html
- Pytest documentation: https://docs.pytest.org/

Tautan dokumentasi umum ini merupakan referensi awal, belum diverifikasi dalam sesi penyusunan SDD. Mahasiswa perlu membuka sumber yang dipakai, mencatat tanggal akses dan menyusun daftar pustaka sesuai format akademik yang dipilih. Jangan membuat kutipan jurnal atau DOI yang tidak diverifikasi.

## 16. Definition of Done dan checklist pengumpulan

- [ ] Mahasiswa memahami setiap modul dan dapat menjelaskan algoritma tanpa membaca kode.
- [ ] Program dapat dijalankan dari lingkungan bersih mengikuti README.
- [ ] Tiga fitur inti berjalan dan keluaran dapat diperlihatkan.
- [ ] Dataset demo dilabeli simulasi; tidak ada data pribadi tanpa izin.
- [ ] Perhitungan contoh cocok dengan hasil aktual.
- [ ] Tes penting lulus atau keterbatasan dicatat secara transparan.
- [ ] File Python mengikuti format NamaProgram_namamahasiswa.py dan modul pendukung disertakan.
- [ ] Cover identitas lengkap, laporan sepuluh bagian, screenshot aktual.
- [ ] Video asli tanpa edit, bukti identitas, link Drive dapat diakses dosen.
- [ ] Daftar pustaka aktual dan pengumpulan melalui Google Form.

## 17. Instruksi awal yang dapat diberikan kepada Codex

Baca SDD ini dan ketentuan UAS. Bertindak sebagai tutor dan reviewer Python. Mulai dari M1: jelaskan struktur proyek, model data, dan cara membuat dataset sintetis; berikan tugas implementasi kecil yang dapat saya kerjakan sendiri. Setelah saya menulis kode, tinjau kesesuaiannya dengan kriteria penerimaan dan bantu saya memahami kesalahan. Jangan mengerjakan seluruh proyek atau membuat bukti hasil atas nama saya. Jangan lanjut milestone sebelum saya memahami dan memverifikasi tahap sebelumnya. Catat keputusan yang berbeda dari SDD dan hasil tes yang benar-benar dijalankan.
