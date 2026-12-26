"""Susun laporan Word dan PDF dari sumber proyek. Dependensi dokumen: python-docx, ReportLab, Pillow."""
import inspect
import ast
import sys
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image as PilImage, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, Preformatted, KeepTogether

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from edupath import analytics, recommender, validation, db

NAME="Satya Irvani Rasya"
PRODI="Pendidikan Teknik Informatika dan Komputer"
STEM=ROOT/"Laporan_UAS_Data_Raya_Satya_Irvani_Rasya"
MEDIA=ROOT/"docs"/"bukti"
fonts=Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("TNR",str(fonts/"times.ttf")))
pdfmetrics.registerFont(TTFont("TNRB",str(fonts/"timesbd.ttf")))
pdfmetrics.registerFont(TTFont("Consolas",str(fonts/"consola.ttf")))
word=Document()
section=word.sections[0]
section.page_width,section.page_height=Inches(8.5),Inches(11)
section.left_margin=section.right_margin=Inches(1)
section.top_margin=Inches(.65)
section.bottom_margin=Inches(.7)
style=word.styles["Normal"]
style.font.name="Times New Roman"
style.font.size=Pt(11)
style.paragraph_format.space_after=Pt(6)
style.paragraph_format.line_spacing=1.15
footer_para=section.footer.paragraphs[0]
footer_para.alignment=WD_ALIGN_PARAGRAPH.CENTER
number=OxmlElement("w:fldSimple")
number.set(qn("w:instr"),"PAGE")
footer_para._p.append(number)
word.core_properties.author=NAME
word.core_properties.title="EduPath: Sistem Rekomendasi Pembelajaran Informatika"
story=[]
normal=ParagraphStyle("isi",fontName="TNR",fontSize=11,leading=14,alignment=TA_JUSTIFY,spaceAfter=6)
head=ParagraphStyle("judul",fontName="TNRB",fontSize=12,leading=15,spaceBefore=6,spaceAfter=5)
def p(text):
    q=word.add_paragraph(text)
    q.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    story.append(Paragraph(escape(text),normal))
def h(text):
    q=word.add_paragraph()
    run=q.add_run(text)
    run.bold=True
    run.font.size=Pt(12)
    q.paragraph_format.keep_with_next=True
    story.append(Paragraph(escape(text),head))
def center(text,size=12,bold=False):
    q=word.add_paragraph()
    q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=q.add_run(text)
    r.bold=bold
    r.font.size=Pt(size)
    story.append(Paragraph(escape(text),ParagraphStyle("c",fontName="TNRB" if bold else "TNR",fontSize=size,leading=size+4,spaceAfter=7,alignment=TA_CENTER)))
def page():
    word.add_page_break()
    story.append(PageBreak())
def tab(rows,widths):
    t=word.add_table(rows=0,cols=len(widths))
    t.style="Table Grid"
    t.autofit=False
    for col,w in zip(t.columns,widths):col.width=Pt(w)
    rich=[]
    for i,row in enumerate(rows):
        cells=t.add_row().cells
        pdfrow=[]
        for c,s,w in zip(cells,row,widths):
            c.width=Pt(w)
            q=c.paragraphs[0]
            q.paragraph_format.space_after=Pt(2)
            r=q.add_run(str(s));r.bold=i==0;r.font.size=Pt(10)
            pdfrow.append(Paragraph(escape(str(s)),ParagraphStyle("t",fontName="TNRB" if i==0 else "TNR",fontSize=10,leading=13)))
        rich.append(pdfrow)
    obj=Table(rich,colWidths=widths,repeatRows=1)
    obj.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.5,colors.black),("VALIGN",(0,0),(-1,-1),"TOP"),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#eeeeee"))]))
    story.extend([obj,Spacer(1,8)])
def picture(file,width,caption=""):
    path=MEDIA/file
    with PilImage.open(path) as im:w,ht=im.size
    q=word.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    q.add_run().add_picture(str(path),width=Pt(width))
    story.append(Image(str(path),width=width,height=width*ht/w))
    if caption:center(caption,9)

def code(text, label=None):
    """Satu blok per cuplikan, dengan indentasi Python yang bisa disalin."""
    text=text.strip("\n")
    pdf_block=[]
    if label:
        label_para=word.add_paragraph()
        label_para.paragraph_format.keep_with_next=True
        run=label_para.add_run(label)
        run.bold=True
        run.font.size=Pt(9)
        pdf_block.append(Paragraph(escape(label),ParagraphStyle(
            "labelKode",fontName="TNRB",fontSize=9,leading=12,spaceAfter=3)))
    para=word.add_paragraph()
    fmt=para.paragraph_format
    fmt.keep_together=True
    fmt.left_indent=Pt(6)
    fmt.space_after=Pt(6)
    fmt.line_spacing=Pt(11)
    shading=OxmlElement("w:shd")
    shading.set(qn("w:fill"),"F1F4F5")
    para._p.get_or_add_pPr().append(shading)
    run=para.add_run(text)
    run.font.name="Consolas"
    run.font.size=Pt(9)
    code_style=ParagraphStyle("kode",fontName="Consolas",fontSize=9,leading=11)
    panel=Table([[Preformatted(text,code_style)]],colWidths=[456])
    panel.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#f1f4f5")),
                               ("LEFTPADDING",(0,0),(-1,-1),7)]))
    story.extend([KeepTogether([*pdf_block,panel]),Spacer(1,6)])

# Kop: pertahankan logo, alamat, ukuran Letter, garis tabel dan posisi kolom dari soal.
picture("kop-unj.png",456)
center("1. Halaman Judul",12)
center("LAPORAN PROYEK UJIAN AKHIR SEMESTER",15,True)
center("MATA KULIAH DATA RAYA",14,True)
picture("logo-unj.png",76)
center("EduPath",22,True)
center("Sistem Rekomendasi Pembelajaran Informatika Berdasarkan Hasil Evaluasi Siswa",15,True)
center("Disusun oleh")
center(NAME,14,True)
center("NIM: ........................................")
center("Program Studi "+PRODI)
center("Dosen pengampu: Dr. Dina Rahmi Darman M.Pd.")
center("Universitas Negeri Jakarta",14,True)
center("2026")
page()
h("2. Identifikasi Permasalahan")
p("Dua siswa dengan rerata kelas yang sama dapat membutuhkan latihan yang berbeda. Seorang siswa dapat memahami variabel tetapi kesulitan menelusuri perulangan. Nilai akhir saja tidak menunjukkan topik yang perlu diulang, bukti yang mendasarinya, atau prasyarat yang belum dipelajari. Masalah ini menjadi dasar rancangan EduPath. Data proyek berupa simulasi sehingga laporan ini tidak menyimpulkan kondisi sekolah tertentu.")
p("Skala penilaian juga berbeda. Nilai 7 dari 10 dan 70 dari 100 menunjukkan proporsi pencapaian yang sama. Mengambil rerata kedua angka mentah akan memberi hasil 38,5. Guru memerlukan satuan yang seragam sebelum membandingkan bukti belajar.")
h("3. Solusi yang Ditawarkan")
p("EduPath menghubungkan evaluasi dengan siswa, topik, dan tanggal. Setelah pengguna memilih periode, aplikasi menghitung penguasaan setiap topik dan mencocokkannya dengan materi penguatan, latihan, atau pengayaan. Guru dapat melihat perhitungan, membaca alasan pemilihan materi, dan memeriksa kembali hasil setelah evaluasi berikutnya.")
tab([["Kebutuhan operator","Tindakan dalam aplikasi","Keluaran"],["Mengelola nilai","Memuat demo, mengimpor CSV, atau mengisi formulir","Riwayat per siswa dan asal data"],["Memahami perkembangan","Memilih kelas, siswa dan tanggal","Rerata harian, penguasaan topik, bukti dan cakupan"],["Menyusun tindak lanjut","Memeriksa prioritas dan rantai prasyarat","Materi aktif, materi tertunda atau asesmen diagnostik"]],[109,167,180])
p("Aplikasi dirancang untuk satu operator lokal. Guru tetap menentukan tindak lanjut berdasarkan konteks pembelajaran. Skor prioritas berfungsi untuk menyusun urutan materi. Efektivitas terhadap hasil belajar memerlukan pengujian pendidikan tersendiri.")
page()
h("4. Rencana Program yang Akan Dibuat")
p("Arsitektur berbentuk satu aplikasi modular. Lapisan antarmuka menerima interaksi pengguna, modul domain mengolah nilai, dan repository menangani transaksi. Kedua pilihan antarmuka menggunakan repository serta fungsi analisis yang sama.")
def diagram(file,boxes):
    im=PilImage.new("RGB",(1500,120+125*len(boxes)),"white")
    d=ImageDraw.Draw(im); f=ImageFont.truetype(str(fonts/"times.ttf"),34)
    for i,(left,right) in enumerate(boxes):
        y=30+i*125
        d.rectangle((70,y,1430,y+78),outline="#26394b",width=3)
        d.text((100,y+39),left,font=f,anchor="lm",fill="#142733")
        d.text((620,y+39),right,font=f,anchor="lm",fill="#142733")
        if i<len(boxes)-1:
            d.line((750,y+78,750,y+120),fill="#26394b",width=4)
            d.polygon([(742,y+110),(758,y+110),(750,y+122)],fill="#26394b")
    im.crop((25,5,1475,30+(len(boxes)-1)*125+95)).save(MEDIA/file)
diagram("alur.png",[("1. Akuisisi","CSV UTF-8, formulir, atau generator demo"),("2. Pemeriksaan","Header, nilai, tanggal, ID, duplikat dan konflik"),("3. Penyimpanan","Satu transaksi ke SQLite untuk satu batch"),("4. Pengolahan","Filter, normalisasi, agregasi siswa dan topik"),("5. Rekomendasi","Kategori, prioritas, prasyarat dan materi"),("6. Penyajian","Dashboard, riwayat, katalog dan ekspor CSV")])
picture("alur.png",435,"Gambar 1. Alur satu evaluasi sejak diterima sampai menjadi rekomendasi.")
tab([["Teknologi","Alasan penggunaan"],["Python dan SQLite","Distribusi lokal, transaksi atomik, relasi dan indeks tanpa server database terpisah."],["Pandas dan NumPy","Pengelompokan data per siswa dan topik serta pembentukan batch benchmark yang dapat diulang."],["Streamlit dan Plotly","Antarmuka primer dalam SDD dan visualisasi interaktif ketika paket tersedia."],["Flask, HTML dan CSS","Mode lokal yang teruji pada komputer proyek. Formulir, filter, unduhan dan navigasi bekerja melalui peramban."],["unittest dan pytest","Kasus uji dapat dijalankan dengan unittest. Pytest dapat menemukan kelas uji yang sama setelah dipasang."]],[125,331])
page()
h("4.1 Struktur folder dan tanggung jawab berkas")
tab([["Lokasi","Isi dan fungsi"],["EduPath_Satya_Irvani_Rasya.py","Titik masuk. Mendeteksi konteks Streamlit, atau menjalankan server lokal."],["Jalankan EduPath.cmd","Peluncur Windows. Memilih Streamlit di .venv bila lengkap, kemudian mencoba mode lokal pada Python 3.10."],["edupath/config.py","Path proyek, lokasi database, kolom CSV, ambang 75 dan 90 serta kategori."],["edupath/demo_data.py","Definisi siswa, enam topik, 18 materi, generator evaluasi dan penulis CSV."],["edupath/db.py","Membuka koneksi, mengaktifkan foreign key, menyiapkan tabel, menyimpan batch dan mereset demo."],["edupath/validation.py","Membaca CSV dan menghasilkan baris siap simpan, pratinjau, duplikat, konflik serta daftar kesalahan."],["edupath/analytics.py","Filter tanggal inklusif, normalisasi, rata-rata penguasaan per siswa dan ringkasan kelas."],["edupath/recommender.py","Penelusuran rantai prasyarat, pencocokan materi serta pengurutan rekomendasi."],["edupath/export.py dan benchmark.py","Ekspor teks secara aman untuk spreadsheet dan pengukuran waktu agregasi."],["edupath/views.py dan management.py","Halaman dan formulir Streamlit. Interaksi operator memanggil repository dan fungsi domain."],["edupath/offline.py","Rute web lokal. Menyiapkan data tampilan, menangani POST, sesi konfirmasi dan unduhan."],["edupath/templates/ dan static/","local.html merender data dan formulir. local.css mengatur tipografi, sidebar, tabel dan susunan layar sempit."],["data/ dan .streamlit/","Empat CSV simulasi, database runtime edupath.db serta konfigurasi tema dan alamat lokal Streamlit."],["tests/ dan docs/bukti/","Pengujian repository, domain dan antarmuka. Bukti gambar dan diagram yang dipakai dalam laporan."],["Berkas pada root","SDD, PDF soal, template CSV, daftar dependensi, README dan laporan uji."]],[165,291])
page()
h("4.2 Model data dan hubungan antartabel")
tab([["Entitas","Kunci dan atribut penting","Aturan"],["students","student_id, display_name, class_name","ID unik bertipe teks."],["topics","topic_id, title, subject, prerequisite_id","Induk opsional menunjuk topic_id. Rantai diperiksa terhadap siklus."],["evaluations","evaluation_id, student_id, topic_id, evaluated_on, score, max_score, origin","Satu baris untuk satu evaluasi. Nilai 0 sampai maksimum, maksimum positif."],["materials","material_id, topic_id, level, title, goal, content, exercise, target, duration_min, source","Tiap tingkat menyimpan tujuan, contoh, latihan dan target keberhasilan."]],[69,185,202])
diagram("relasi.png",[("students (1)","evaluations (banyak) melalui student_id"),("topics (1)","evaluations (banyak) melalui topic_id"),("topics (1)","materials (banyak) melalui topic_id"),("topics induk (0 atau 1)","topics anak (banyak) melalui prerequisite_id")])
# Setiap baris diagram relasi berdiri sendiri.
im=PilImage.open(MEDIA/"relasi.png")
d=ImageDraw.Draw(im)
for i in range(3):d.rectangle((680,104+i*125,770,148+i*125),fill="white")
im.save(MEDIA/"relasi.png")
picture("relasi.png",440,"Gambar 2. Kardinalitas dibaca per baris dari kiri ke kanan.")
p("Indeks pada student_id, topic_id dan evaluated_on mendukung penelusuran evaluasi. Rekomendasi dihitung dari data terpilih saat halaman dimuat. Menambah evaluasi dapat mengubah kategori tanpa memerlukan pembaruan tabel rekomendasi.")
page()
h("4.3 Isi CSV dan prosedur impor")
tab([["Berkas","Bentuk dataset simulasi"],["data/students.csv","30 ID S001 sampai S030. Kelas X-A dan X-B masing-masing memuat 15 siswa."],["data/topics.csv","6 topik dari algoritma sampai pengolahan list. prerequisite_id kosong menyatakan topik dasar."],["data/materials.csv","18 materi, yaitu 3 tingkat per topik, dengan durasi 10, 20 atau 30 menit."],["data/evaluations.csv","540 observasi, hasil 30 siswa × 6 topik × 3 kesempatan. ID demo diawali D."],["EduPath_Template_Evaluasi.csv","Template lengkap sumber dengan 540 evaluasi berawalan E. Isinya berbeda dari hasil generator."]],[170,286])
h("Contoh baris asli data/evaluations.csv")
code("\n".join((ROOT/"data/evaluations.csv").read_text().splitlines()[:4]))
p("Kolom pertama mengidentifikasi evaluasi. Dua kolom berikutnya merujuk siswa dan topik terdaftar. Tanggal memakai YYYY-MM-DD. score adalah nilai yang diperoleh dan max_score adalah penyebut. Pada D0001, 7,1 dari 10 menghasilkan 71 persen. Tanda desimal di CSV berupa titik agar koma tetap berfungsi sebagai pemisah kolom.")
p("Generator memakai seed 42 dan tanggal tetap 1, 8, dan 15 Desember 2026. Rentang maksimum berubah antara 10, 100, dan 20. ID sebagai teks menjaga nol awal. Program menolak header keliru, ID kosong atau asing, tanggal masa depan, nilai negatif, NaN, Infinity dan maksimum nol. Batas impor 10.000.000 byte dan 100.000 baris.")
p("Jika ID dan seluruh isi sama, baris dilewati. Jika ID sama tetapi isinya berbeda, operator menerima konflik dan batch dibatalkan. Pratinjau menampilkan paling banyak sepuluh baris pertama. Pemeriksaan tetap meliputi seluruh isi. Pengguna menekan konfirmasi sebelum penyimpanan.")
page()
h("5. Deskripsi Program")
h("5.1 Dari evaluasi menjadi penguasaan")
p("Filter berlaku sebelum agregasi. Setiap nilai diubah menjadi persentase dengan rumus 100 × score / max_score. Penguasaan merupakan rerata persentase tiap pasangan siswa dan topik. Setiap evaluasi mempunyai bobot sama. Pembulatan digunakan saat angka ditampilkan.")
tab([["Penguasaan","Status","Tindak lanjut"],["Kurang dari 75","Perlu penguatan","Materi remedial"],["75 sampai kurang dari 90","Cukup menguasai","Latihan"],["90 sampai 100","Menguasai","Pengayaan"],["Belum ada nilai","Belum dievaluasi","Asesmen diagnostik"]],[136,140,180])
p("S003 dan S004 dapat memiliki jumlah evaluasi berbeda. Dalam analisis kelas, aplikasi menghitung penguasaan masing-masing siswa pada suatu topik terlebih dahulu, kemudian merata-ratakannya. Pendekatan ini memberi setiap siswa yang dinilai bobot sama. Evaluasi yang baru satu kali diberi label bukti terbatas. Cakupan menunjukkan banyaknya pasangan siswa dan topik yang telah dinilai.")
h("5.2 Prioritas dan prasyarat")
p("Kesenjangan = 100 dikurangi penguasaan. Dependency bernilai 100 jika topik menjadi prasyarat langsung setidaknya satu topik katalog, atau 0 untuk topik lain. Prioritas = 0,8 × kesenjangan + 0,2 × dependency. Urutan seleksi adalah kategori penguatan, latihan, pengayaan, lalu prioritas menurun dan ID topik menaik.")
p("Rantai prasyarat Fungsi (T05) adalah Perulangan (T04), Percabangan (T03), lalu Variabel dan tipe data (T02). Satu prasyarat yang belum dinilai atau belum mencapai 75 membuat materi lanjutan tertunda. Materi aktif dicocokkan dengan pasangan ID topik dan tingkat. Bila ada lebih dari satu pilihan, ID materi terkecil dipilih. Ringkasan menampilkan paling banyak tiga materi aktif.")
page()
h("5.3 Contoh telusur dan interpretasi hasil")
p("Pada dataset demo, D0001, D0002 dan D0003 menghasilkan 71, 74,8 dan 74. Penguasaan S001 pada T01 menjadi (71 + 74,8 + 74) / 3 = 73,2667. T01 tidak menjadi prasyarat topik lain. Prioritasnya sekitar 21,39. Guru dapat membuka materi penguatan T01 dan meninjau kembali penguasaan setelah penilaian berikutnya.")
p("Contoh uji manual dalam SDD memakai data berbeda. Untuk T01, 6/10 dan 70/100 menghasilkan 60 dan 70. Penguasaan 65 memberi prioritas 28. T02 dengan 8/10 mendapat penguasaan 80 dan prioritas 36 karena menjadi prasyarat. T01 tetap lebih dahulu karena kategori penguatan. Tambahan nilai 100/100 pada T01 menghasilkan 76,67 dan kategori latihan.")
h("5.4 Penerapan konsep Data Raya")
tab([["Dimensi","Penerapan dalam proyek"],["Volume","Pengukuran normalisasi dan agregasi pada 540, 10.000 dan 100.000 baris sintetis."],["Velocity","Setelah evaluasi disimpan, permintaan halaman berikutnya membaca data terbaru dan menghitung ulang."],["Variety","Formulir serta berkas CSV masuk melalui kontrak evaluasi yang sama."],["Veracity","Aturan nilai dan tanggal, foreign key, jejak asal data serta transaksi batch menjaga konsistensi."],["Value","Guru mendapat keputusan operasional berupa topik prioritas, aktivitas, durasi dan target."]],[81,375])
p("Benchmark mengukur normalisasi dan agregasi di memori sebanyak tiga kali untuk tiap ukuran, lalu menghitung median. Pada pengukuran terdokumentasi dengan Python 3.13.3 dan Pandas 3.0.1, median untuk 540 baris adalah 56,848 ms, untuk 10.000 baris 24,937 ms dan untuk 100.000 baris 45,194 ms. Angka ini bergantung pada mesin dan kondisi pengukuran. Buka Ekspor dan Laporan untuk mengulanginya. Ukuran simulasi menunjukkan prinsip pemrosesan dan skalabilitas secara konseptual.")
page()
h("6. Cara Program Dijalankan")
p("Pada komputer proyek, buka folder EduPath lalu klik dua kali Jalankan EduPath.cmd. Peluncur mencoba lingkungan Streamlit terlebih dahulu. Jika dependensi primer belum lengkap, program memakai Flask, Pandas dan NumPy yang tersedia pada Python 3.10. Server memilih port lokal yang kosong, mencetak alamat, dan membuka peramban. Terminal perlu tetap terbuka selama program dipakai.")
code('py -3.10 EduPath_Satya_Irvani_Rasya.py')
p("Pada instalasi Python 3.11 yang memiliki akses paket, jalankan perintah berikut dari direktori proyek untuk memakai antarmuka Streamlit.")
code('py -3.11 -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n.\\.venv\\Scripts\\python.exe -m streamlit run EduPath_Satya_Irvani_Rasya.py')
tab([["Langkah demonstrasi","Hasil yang diperiksa"],["1. Masuk Manajemen Data dan muat contoh dua kali.","Jumlah tetap 540 evaluasi pada database baru."],["2. Buka Dashboard Analytics dan pilih S001.","Terdapat 18 evaluasi dalam rentang yang memuat ketiga tanggal demo."],["3. Buka rekomendasi untuk siswa yang sama.","Lihat alasan numerik, status prasyarat, latihan dan durasi."],["4. Daftarkan siswa uji lalu masukkan 6/10 dan 70/100 pada T01.","Penguasaan 65. Tambah 100/100 untuk menguji perubahan menjadi 76,67."],["5. Buka Ekspor dan Laporan lalu pilih siswa dan tanggal.","Isi unduhan sesuai filter. Benchmark menampilkan tiga waktu dan median."],["6. Tekan Ctrl+C pada terminal.","Server berhenti. SQLite menyimpan evaluasi untuk sesi berikutnya."]],[220,236])
h("Verifikasi aktual")
p("Pada Python 3.10.11, sebanyak 15 tes lulus dan satu tes khusus Streamlit dilewati karena paket belum tersedia. Pengujian mencakup database sementara, aturan domain dan permintaan web ke sepuluh halaman saat belum ada evaluasi serta sesudah memuat demo. Alur input, impor dua tahap, rekomendasi 65, ekspor, dan reset demo diuji. Permintaan HTTP ke server lokal untuk halaman dashboard memperoleh status 200.")
page()
h("7. Kode Program")
p("Cuplikan berikut berasal dari berkas implementasi yang disertakan dalam paket program. Fungsi normalize_scores menerima DataFrame evaluasi valid dan mengembalikan salinan dengan kolom normalized_score. Fungsi classify menerima nilai numerik atau kosong dan menghasilkan label.")
def listing(function, formatted=None):
    original=inspect.getsource(function)
    text=formatted or original
    assert ast.dump(ast.parse(text)) == ast.dump(ast.parse(original))
    label=f"{function.__module__.replace('.', '/')}.py | {function.__name__}"
    code(text,label)

listing(analytics.normalize_scores,'''def normalize_scores(evals):
    return evals.assign(
        normalized_score=(
            evals.score.astype(float)
            / evals.max_score.astype(float)
            * 100
        )
    )''')
listing(analytics.classify)
p("calculate_mastery membangun semua pasangan siswa dan topik, menghitung rerata serta banyak evaluasi, kemudian melakukan left join. Langkah ini mempertahankan topik yang belum dievaluasi.")
listing(analytics.calculate_mastery,'''def calculate_mastery(normalized, students, topics):
    pairs = students.merge(topics[["topic_id", "title"]], how="cross")
    grouped = (
        normalized.groupby(["student_id", "topic_id"])
        .normalized_score.agg(mastery="mean", count="size")
        .reset_index()
    )
    result = pairs.merge(grouped, on=["student_id", "topic_id"], how="left")
    result["count"] = result["count"].fillna(0).astype(int)
    result["status"] = result.mastery.map(classify)
    result["evidence"] = result["count"].map(
        lambda n: "Belum ada" if n == 0
        else "Bukti terbatas" if n == 1
        else "Tersedia"
    )
    return result''')
page()
h("7.1 Integritas penyimpanan")
listing(db.save)
p("BEGIN IMMEDIATE mengambil akses tulis sebelum pengecekan ulang terhadap ID yang sudah ada. Objek result berisi baris valid, duplikat dan kesalahan. Parameter SQL memisahkan data dari perintah. Dengan context manager koneksi, kegagalan SQL di tengah batch menyebabkan rollback.")
h("7.2 Graf prasyarat dan pembentukan rekomendasi")
listing(recommender.chains)
p("Dictionary parents memetakan satu topik ke induknya. Setiap penelusuran mengumpulkan urutan induk dalam list. Penemuan kembali simpul di lintasan yang sama menandakan siklus. Prasyarat yang tidak tercantum dalam katalog juga ditolak.")
page()
h("7.3 Penentuan prioritas materi")
lines=inspect.getsource(recommender.recommend).splitlines()
start=next(i for i,l in enumerate(lines) if "blocked =" in l)
excerpt="\n".join(l[12:] for l in lines[start:start+5])
formatted='''blocked = [
    p for p in reversed(paths[tid])
    if pd.isna(scores.get(p)) or scores[p] < PASS
]
dependency = 100 if tid in parents else 0
priority = None if rank == 3 else .8 * (100 - value) + .2 * dependency
state = (
    "Asesmen diagnostik" if rank == 3
    else "Tertunda" if blocked
    else "Aktif"
)
material = catalog.get((tid, LEVELS[rank])) if rank < 3 else None'''
assert ast.dump(ast.parse(excerpt)) == ast.dump(ast.parse(formatted))
code(formatted,"edupath/recommender.py | recommend (cuplikan)")
p("blocked berisi prasyarat yang masih kosong atau di bawah ambang. Rank menentukan kategori. Nilai priority kosong untuk asesmen diagnostik. Status Aktif menunjukkan seluruh prasyarat terpenuhi. Keluaran lengkap membawa alasan, tujuan, contoh, latihan dan target.")
h("7.4 Pembagian pengujian")
tab([["Berkas tes","Contoh kondisi yang diuji"],["test_repository.py","Foreign key aktif, idempotensi demo, konflik ID, transaksi gagal serta validasi template sumber."],["test_domain.py","Batas 75 dan 90, data kosong, pemeriksaan prasyarat transitif, siklus dan ekspor terfilter."],["test_offline.py","Sepuluh rute, input manual, impor dua tahap, ekspor, benchmark dan reset demo."],["test_pages.py","Navigasi dan input lewat Streamlit AppTest. Memerlukan Streamlit terpasang."]],[135,321])
page()
h("8. Screenshot Hasil Program")
p("Gambar berikut diambil dari halaman mode lokal yang sedang berjalan di Windows menggunakan komponen peramban sistem. Sesi dokumentasi menggunakan database sementara berisi 540 evaluasi simulasi. Data pengguna tidak diubah.")
picture("beranda.png",456,"Gambar 3. Beranda dengan ringkasan 30 siswa dan 540 evaluasi.")
p("Menu Jelajahi topik menghubungkan topik dengan materi dan prasyaratnya. Ruang analisis menyediakan akses langsung ke profil siswa, rencana belajar, dan analisis kelas.")
page()
h("8.1 Input evaluasi")
picture("input.png",456,"Gambar 4. Formulir pencatatan evaluasi manual.")
p("Formulir menghubungkan satu siswa dengan satu topik dan satu tanggal. Isilah pembilang serta nilai maksimum sesuai lembar penilaian. ID evaluasi dibuat secara otomatis saat data disimpan.")
page()
h("8.2 Hasil pengolahan evaluasi")
picture("dashboard.png",456,"Gambar 5. Hasil agregasi S001 dengan 18 evaluasi dan cakupan enam topik.")
p("Dari enam topik S001, dua mencapai sedikitnya 75. Ketuntasan adalah 2 / 6 x 100 = 33,3 persen. Empat topik lain memerlukan penguatan. Grafik harian menghitung rerata persentase evaluasi pada masing-masing tanggal.")
page()
h("8.3 Hasil rekomendasi pembelajaran")
picture("rekomendasi.png",456,"Gambar 6. Rekomendasi siswa S001 dari data simulasi.")
p("Untuk mereproduksi tampilan ini, muat dataset contoh, pilih S001 dan gunakan rentang tanggal yang mencakup 1, 8 serta 15 Desember 2026. Periksa kolom alasan dan prasyarat untuk menghubungkan hasil perhitungan dengan latihan yang disarankan.")
h("9. Link Program dan Dokumentasi")
p("Berkas utama: EduPath_Satya_Irvani_Rasya.py. Paket pendamping memuat modul edupath, dataset, template, pengujian, panduan menjalankan aplikasi dan bukti hasil. Setelah mengunggah paket dan video demonstrasi asli tanpa edit ke Google Drive, isi tautan yang dapat dibuka oleh dosen.")
p("Tautan Google Drive: ................................................................................")
h("10. Daftar Pustaka")
p("Universitas Negeri Jakarta. 2026. UAS Data Raya dan Pemprograman 19 Desember 2026. Dokumen soal proyek, halaman 1 dan 2.")
p("EduPath. 2026. Software Design Document, versi 1.0. SDD_EduPath.md. Spesifikasi model data, aturan penguasaan, pemilihan materi dan skenario uji.")
p("EduPath. 2026. EduPath_Template_Evaluasi.csv, data/evaluations.csv, kode sumber aplikasi dan TEST_REPORT.md. Artefak lokal untuk kontrak input, contoh perhitungan dan hasil pengujian.")
word.save(STEM.with_suffix(".docx"))
def footer(c,doc):
    c.setFont("TNR",9)
    c.drawCentredString(306,24,str(doc.page))
pdf=SimpleDocTemplate(str(STEM.with_suffix(".pdf")),pagesize=letter,leftMargin=72,rightMargin=72,
                      topMargin=32,bottomMargin=39,title=word.core_properties.title,author=NAME)
pdf.build(story,onFirstPage=footer,onLaterPages=footer)
