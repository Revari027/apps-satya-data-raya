import csv
import random
from .config import DATA, FIELDS, LEVELS

TOPICS = [
    ("T01", "Algoritma dan pseudocode", None),
    ("T02", "Variabel dan tipe data", None),
    ("T03", "Percabangan", "T02"),
    ("T04", "Perulangan", "T03"),
    ("T05", "Fungsi", "T04"),
    ("T06", "List dan pengolahan data", "T04"),
]
# Tujuan, konsep/contoh dan latihan spesifik setiap tingkat.
LESSONS = [
    [("Mengurutkan instruksi", "INPUT x lalu OUTPUT x menampilkan masukan.", "Susun tiga langkah membaca dan mencetak umur."),
     ("Menyusun pseudocode", "luas ← panjang × lebar", "Tulis algoritma luas dan telusuri dua pasangan input."),
     ("Menguji algoritma", "Masukan kosong memerlukan cabang khusus.", "Rancang tiga kasus batas untuk rata-rata.")],
    [("Mengenali tipe", "12 adalah bilangan, sedangkan '12' adalah teks.", "Kelompokkan lima nilai menurut tipenya."),
     ("Mengonversi masukan", "int('8') + 2 menghasilkan 10.", "Hitung total dua masukan angka berbentuk teks."),
     ("Memilih representasi", "ID '001' kehilangan nol awal jika dikonversi menjadi int.", "Jelaskan tipe untuk tiga kolom identitas dan skor.")],
    [("Membaca kondisi", "Skor 75 memenuhi skor >= 75.", "Telusuri keluaran untuk skor 74 dan 75."),
     ("Menyusun dua cabang", "if hujan memilih kegiatan dalam ruangan.", "Buat dua keluaran untuk kondisi cuaca."),
     ("Meninjau batas kategori", "Urutan pemeriksaan >=90 sebelum >=75 menjaga kategori.", "Uji kategori pada empat nilai di sekitar batas.")],
    [("Menelusuri pencacah", "range(3) memberikan 0, 1, 2.", "Catat nilai pencacah pada empat iterasi."),
     ("Menjumlahkan nilai", "total dimulai dari nol dan bertambah pada setiap iterasi.", "Telusuri total untuk [4, 2, 7]."),
     ("Membandingkan iterasi", "Satu lintasan dapat menghitung jumlah dan banyak nilai.", "Bandingkan jumlah kunjungan dua algoritma rerata.")],
    [("Mengenali parameter", "kuadrat(3) memakai 3 sebagai argumen.", "Telusuri keluaran kuadrat untuk 0 dan 4."),
     ("Mengembalikan hasil", "return panjang * lebar mengembalikan luas.", "Tulis fungsi luas dan uji dua ukuran."),
     ("Merancang kontrak fungsi", "Rerata daftar kosong memerlukan keputusan eksplisit.", "Tentukan kontrak dan tiga pengujian fungsi rerata.")],
    [("Mengakses elemen", "nilai[0] mengambil elemen pertama.", "Ambil nilai pertama dan terakhir dari tiga skor."),
     ("Menyaring daftar", "Kondisi nilai >= 75 memilih skor tuntas.", "Saring [55, 75, 92] dan periksa hasil."),
     ("Meringkas kelompok", "Daftar skor per kelas dapat diringkas dengan rerata.", "Bandingkan dua kelas dengan jumlah siswa berbeda.")],
]


def masters():
    students = [(f"S{i:03}", f"Siswa {i:03}", "X-A" if i <= 15 else "X-B") for i in range(1, 31)]
    topics = [(tid, title, "Informatika", parent) for tid, title, parent in TOPICS]
    materials = []
    for (tid, title, _), lessons in zip(TOPICS, LESSONS):
        for i, (goal, example, exercise) in enumerate(lessons):
            materials.append((f"M{tid[1:]}{i+1}", tid, LEVELS[i], goal, goal, example,
                              exercise, f"Selesaikan tugas “{exercise}” dan jelaskan hasilnya.",
                              10 + 10*i, "Katalog lokal EduPath"))
    return students, topics, materials


def demo_rows():
    rng = random.Random(42)
    rows = []
    for student, _, _ in masters()[0]:
        for topic, _, _ in TOPICS:
            baseline = rng.uniform(40, 100)
            for day, maximum in [(1, 10), (8, 100), (15, 20)]:
                percent = min(100, max(0, baseline + rng.uniform(-8, 8)))
                rows.append((f"D{len(rows)+1:04}", student, topic, f"2026-12-{day:02}",
                             round(maximum * percent / 100, 1), maximum))
    return rows


def write_data():
    DATA.mkdir(exist_ok=True)
    tables = zip(["students", "topics", "materials", "evaluations"],
                 ["student_id display_name class_name", "topic_id title subject prerequisite_id",
                  "material_id topic_id level title goal content exercise target duration_min source",
                  " ".join(FIELDS)], [*masters(), demo_rows()])
    for name, columns, rows in tables:
        with (DATA / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(columns.split())
            writer.writerows(rows)


if __name__ == "__main__":
    write_data()
