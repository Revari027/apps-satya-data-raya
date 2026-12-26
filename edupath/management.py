import sqlite3
import uuid
from datetime import date
import pandas as pd
import streamlit as st
from .config import FIELDS, ROOT
from .db import add_student, context, reset_demo, save
from .demo_data import demo_rows
from .export import export_csv
from .validation import read_csv


def feedback(result):
    if result.errors:
        st.error("Penyimpanan dibatalkan. Periksa kesalahan berikut.")
        st.dataframe(result.errors)
    else:
        st.success(f"Tersimpan {len(result.rows)} evaluasi. Duplikat dilewati {result.duplicates}.")


def management(conn, students, topics):
    demo, upload, manual = st.tabs(["Dataset Contoh", "Upload Dataset", "Input Manual"])
    with demo:
        rows = demo_rows()
        frame = pd.DataFrame(rows, columns=FIELDS)
        st.subheader("Dataset simulasi Informatika")
        st.caption(f"{len(rows)} evaluasi · {frame.student_id.nunique()} siswa · Desember 2026")
        if st.button("Muat Dataset Contoh", type="primary"):
            with st.spinner("Memuat evaluasi…"):
                feedback(save(conn, rows, "DATA SIMULASI"))
        st.download_button("Unduh Dataset Contoh", export_csv(frame), "DATA_SIMULASI.csv")
        if st.toggle("Preview Dataset"):
            st.dataframe(frame, hide_index=True)
        confirmed = st.checkbox("Saya menyetujui penghapusan evaluasi dataset contoh.")
        if st.button("Reset Dataset Contoh", disabled=not confirmed):
            st.success(f"{reset_demo(conn)} evaluasi contoh dihapus.")
    with upload:
        with st.expander("Daftarkan siswa sebelum impor"):
            with st.form("student", clear_on_submit=True):
                values = [st.text_input(s) for s in ["ID siswa", "Nama tampilan", "Kelas"]]
                if st.form_submit_button("Tambah siswa"):
                    try:
                        add_student(conn, *values)
                        st.success("Siswa terdaftar.")
                    except (ValueError, sqlite3.IntegrityError):
                        st.error("Isi seluruh kolom dan gunakan ID siswa yang unik.")
        st.download_button("Unduh Template Kosong", export_csv(pd.DataFrame(columns=FIELDS)), "template.csv")
        st.download_button("Unduh Template Berisi Contoh Lengkap",
                           (ROOT/"EduPath_Template_Evaluasi.csv").read_bytes(),"DATA_SIMULASI_template.csv")
        file = st.file_uploader("Pilih atau seret CSV evaluasi", type="csv")
        if file:
            raw = file.getvalue()
            with st.spinner("Memeriksa seluruh baris…"):
                result = read_csv(raw, *context(conn))
            st.dataframe(result.preview, hide_index=True)
            invalid = len({e["Baris"] for e in result.errors})
            st.write(f"Valid baru {len(result.rows)} · Bermasalah {invalid} · Duplikat {result.duplicates} · Konflik {result.conflicts}")
            if result.errors:
                errors = pd.DataFrame(result.errors)
                st.dataframe(errors)
                st.download_button("Unduh laporan kesalahan", export_csv(errors), "kesalahan.csv")
            elif st.button("Konfirmasi dan simpan evaluasi", type="primary"):
                feedback(save(conn, result.rows, "Impor CSV"))
                if result.duplicates:
                    st.caption(f"{result.duplicates} duplikat pada pratinjau dilewati.")
    with manual:
        with st.form("manual"):
            names = dict(students[["student_id","display_name"]].values)
            titles = dict(topics[["topic_id","title"]].values)
            sid = st.selectbox("Siswa", list(names), format_func=lambda x:f"{x} · {names[x]}")
            tid = st.selectbox("Topik pembelajaran", list(titles), format_func=titles.get)
            day = st.date_input("Tanggal evaluasi", max_value=date.today())
            score = st.number_input("Nilai yang diperoleh", value=0.0)
            maximum = st.number_input("Nilai maksimum", value=100.0)
            if st.form_submit_button("Simpan evaluasi"):
                row = (uuid.uuid4().hex, sid, tid, day.isoformat(), score, maximum)
                feedback(save(conn, [row], "Input manual"))
