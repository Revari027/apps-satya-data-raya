from contextlib import closing
from datetime import date
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from .analytics import calculate_mastery, class_summary, filtered, normalize_scores
from .benchmark import measure
from .config import PASS, STATUS
from .db import connect, initialize
from .export import export_csv
from .management import management
from .recommender import recommend
from .report import make_pdf

PAGES = ["Beranda", "Dashboard Analytics", "Manajemen Data", "Analisis Siswa",
         "Rekomendasi Pembelajaran", "Analisis Kelas", "Katalog Materi", "Riwayat Evaluasi",
         "Ekspor dan Laporan", "Tentang Aplikasi"]
LABEL = dict(student_id="ID siswa", display_name="Siswa", class_name="Kelas", topic_id="ID topik",
             title="Topik", mastery="Penguasaan", count="Evaluasi", evidence="Bukti", status="Kategori",
             priority="Prioritas", prerequisite="Prasyarat", state="Rencana", material_id="ID materi",
             material="Materi", reason="Alasan", duration_min="Menit", goal="Tujuan", content="Contoh",
             exercise="Latihan", target="Target", students="Siswa dinilai", evaluated_on="Tanggal",
             normalized_score="Nilai normalisasi", evaluation_id="ID evaluasi", score="Nilai",
             max_score="Maksimum", origin="Sumber data")


def table(frame):
    st.dataframe(frame.rename(columns=LABEL), hide_index=True, use_container_width=True)


def chart(fig):
    fig.update_layout(margin=dict(l=4,r=8,t=12,b=8), font_color="#162B45")
    st.plotly_chart(fig, use_container_width=True)


def show_plan(plan, full=False):
    active = plan.loc[plan.state == "Aktif"]
    if active.empty:
        st.info("Belum ada materi aktif. Periksa prasyarat atau lakukan asesmen.")
    for row in active.head(3).itertuples():
        with st.expander(f"{row.title} · {row.status} · {row.material}", expanded=True):
            st.write(row.reason)
            st.caption(f"{row.evidence} · Prasyarat {row.prerequisite}")
            if pd.notna(row.goal):
                st.write(f"Tujuan · {row.goal} ({row.duration_min:g} menit)")
                st.write(f"Contoh · {row.content}")
                st.write(f"Latihan · {row.exercise}")
                st.write(f"Target · {row.target}")
    if full:
        for name in ["Aktif","Tertunda","Asesmen diagnostik"]:
            st.subheader(name)
            table(plan.loc[plan.state == name])


def dashboard(m, normalized, single):
    assessed = m.dropna(subset=["mastery"])
    average = assessed.groupby("student_id").mastery.mean().mean()
    completion = (assessed.mastery >= PASS).mean()*100
    metrics = [("Total siswa",m.student_id.nunique()),("Total evaluasi",len(normalized)),
               ("Rata-rata penguasaan","Belum dinilai" if pd.isna(average) else f"{average:.1f}"),
               ("Ketuntasan","Belum dinilai" if pd.isna(completion) else f"{completion:.1f}%"),
               ("Perlu penguatan",int((assessed.mastery<PASS).sum()))]
    for col,(name,value) in zip(st.columns(5),metrics):
        col.metric(name,value)
    st.caption(f"Cakupan penilaian · {len(assessed)} dari {len(m)} pasangan siswa dan topik.")
    if normalized.empty:
        st.info("Belum ada evaluasi. Muat dataset contoh atau perluas rentang tanggal.")
        return
    a,b = st.columns(2)
    with a:
        st.subheader("Penguasaan per topik")
        fig = px.bar(class_summary(m), x="mastery", y="title", orientation="h", range_x=[0,100],labels=LABEL)
        fig.add_vline(x=PASS,line_dash="dot")
        chart(fig)
    with b:
        st.subheader("Perkembangan nilai")
        trend = normalized.groupby("evaluated_on",as_index=False).normalized_score.mean()
        chart(px.line(trend,x="evaluated_on",y="normalized_score",markers=True,range_y=[0,100],labels=LABEL))
        with st.expander("Tabel rerata harian"):
            table(trend)
    st.subheader("Distribusi kategori penguasaan")
    counts = m.status.value_counts().reindex(STATUS,fill_value=0).rename_axis("Kategori").reset_index(name="Jumlah")
    colors=dict(zip(STATUS,["#db6b65","#e5a846","#40a783","#a9b8c5"]))
    left,right=st.columns(2)
    with left:
        fig=px.pie(counts,names="Kategori",values="Jumlah",hole=.58,color="Kategori",
                   color_discrete_map=colors)
        fig.update_traces(textinfo="label+percent",hovertemplate="%{label}: %{value}<extra></extra>")
        chart(fig)
    with right:
        chart(px.bar(counts,x="Kategori",y="Jumlah",color="Kategori",color_discrete_map=colors))
    st.subheader("Peta penguasaan siswa")
    matrix = m.pivot(index="student_id",columns="title",values="mastery")
    chart(px.imshow(matrix,zmin=0,zmax=100,aspect="auto",color_continuous_scale="Blues",
                    labels=dict(x="Topik",y="Siswa",color="Penguasaan")))
    with st.expander("Tabel detail penguasaan"):
        table(m)
    if not single:
        st.subheader("Buka detail siswa")
        roster=m[["student_id","display_name","class_name"]].drop_duplicates()
        selected=st.selectbox("Pilih siswa dari hasil filter",[None,*roster.student_id],
                              format_func=lambda x: "Pilih siswa" if x is None else
                              f"{roster.loc[roster.student_id==x,'display_name'].iloc[0]} · {x}")
        if selected and st.button("Lihat analisis siswa",key="open_student"):
            st.session_state.selected_student=selected
            st.session_state.next_page=PAGES[3]
            st.rerun()


def workspace(conn, page):
    students, topics, materials, evals = [pd.read_sql_query(f"SELECT * FROM {t}",conn)
                                         for t in ["students","topics","materials","evaluations"]]
    if page == PAGES[2]:
        management(conn,students,topics)
        return
    if page == PAGES[0]:
        st.write("Telusuri hasil evaluasi Informatika dan tentukan materi belajar berikutnya.")
        st.subheader("Mulai dengan data evaluasi")
        st.write("Pilih dataset simulasi atau unggah CSV Anda melalui Manajemen Data.")
        if st.button("Buka Manajemen Data",type="primary",icon=":material/database:"):
            st.session_state.next_page=PAGES[2]
            st.rerun()
        left, right = st.columns(2)
        left.metric("Siswa terdaftar",len(students))
        right.metric("Evaluasi tersimpan",len(evals))
        st.subheader("Jelajahi topik")
        titles = dict(topics[["topic_id","title"]].values)
        for topic in topics.itertuples():
            with st.expander(f"{topic.topic_id} · {topic.title}",icon=":material/menu_book:"):
                st.write(f"Prasyarat: {titles.get(topic.prerequisite_id, 'Topik dasar')}")
                table(materials.loc[materials.topic_id == topic.topic_id, ["goal","duration_min"]])
        return
    if page == PAGES[9]:
        st.write("EduPath membantu guru memilih materi berdasarkan hasil evaluasi per topik. "
                 "Ambang 75 dan 90 serta bobot prioritas 80/20 merupakan asumsi proyek.")
        st.write("Volume diuji melalui benchmark, velocity melalui penghitungan ulang setelah input, "
                 "variety melalui CSV dan formulir, veracity melalui validasi dan transaksi, "
                 "serta value melalui rencana belajar. Simulasi ini mendemonstrasikan prinsip pengolahan data.")
        return
    if page == PAGES[6]:
        titles = dict(topics[["topic_id","title"]].values)
        tid = st.selectbox("Topik",list(titles),format_func=titles.get)
        levels = {"remedial":"Penguatan","practice":"Latihan","enrichment":"Pengayaan"}
        level = st.radio("Tingkat",list(levels),format_func=levels.get,horizontal=True)
        for row in materials.query("topic_id == @tid and level == @level").itertuples():
            st.subheader(row.title)
            st.caption(f"{row.duration_min} menit · {row.source}")
            for key in ["goal","content","exercise","target"]:
                st.write(f"{LABEL[key]} · {getattr(row,key)}")
        return
    a,b,c = st.columns([1,1,2])
    group = a.selectbox("Kelas",[None,*sorted(students.class_name.unique())],format_func=lambda x:x or "Semua kelas")
    roster = students if group is None else students.loc[students.class_name == group]
    ids = list(roster.student_id)
    individual = page in [PAGES[3],PAGES[4]]
    options=ids if individual else [None,*ids]
    if st.session_state.get("student_filter") not in options:
        st.session_state["student_filter"]=options[0] if options else None
    if st.session_state.get("selected_student") in ids and individual:
        chosen=st.session_state.pop("selected_student")
        st.session_state["student_filter"] = chosen
    sid = b.selectbox("Siswa",options,format_func=lambda x:x or "Semua siswa",
                      key="student_filter")
    if sid:
        roster = roster.loc[roster.student_id == sid]
    first = date.fromisoformat(evals.evaluated_on.min()) if len(evals) else date.today()
    dates = c.date_input("Rentang tanggal",(first,date.today()))
    if len(dates)!=2:
        st.info("Pilih tanggal akhir.")
        return
    n = normalize_scores(filtered(evals,roster.student_id,*dates))
    source = ", ".join(sorted(n.origin.unique())) or "Belum ada data"
    st.caption(f"Sumber evaluasi · {source}")
    m = calculate_mastery(n,roster,topics)
    if page == PAGES[1]:
        dashboard(m,n,sid)
        st.subheader("Prioritas belajar")
        if sid:
            show_plan(recommend(m,topics,materials))
        else:
            st.info("Pilih satu siswa untuk melihat tiga rekomendasi aktif teratas.")
    elif page == PAGES[3]:
        dashboard(m,n,sid)
        st.subheader("Rekomendasi dan langkah belajar")
        show_plan(recommend(m,topics,materials),True)
        table(m)
    elif page == PAGES[4]:
        show_plan(recommend(m,topics,materials),True)
    elif page == PAGES[5]:
        st.caption("Setiap siswa yang dinilai memiliki bobot sama pada topik tersebut.")
        table(class_summary(m))
    elif page == PAGES[7]:
        table(n.sort_values("evaluated_on",ascending=False))
    elif page == PAGES[8]:
        st.download_button("Unduh laporan PDF lengkap",make_pdf(m,recommend(m,topics,materials),n,
                           group=group or "",student=sid or "",start=str(dates[0]),end=str(dates[1]),source=source),
                           "EduPath_Laporan.pdf","application/pdf",type="primary")
        for title,frame in [("Analisis",m),("Rekomendasi",recommend(m,topics,materials)),("Riwayat",n)]:
            st.download_button(f"Unduh CSV {title}",export_csv(frame.assign(sumber_filter=source)),
                               f"EduPath_{title}.csv","text/csv")
        st.subheader("Benchmark pengolahan")
        st.caption("Normalisasi dan agregasi penguasaan · tiga pengulangan per ukuran")
        if st.button("Ukur waktu pemrosesan"):
            with st.spinner("Menjalankan benchmark…"):
                st.session_state.benchmark = measure(students,topics)
        if "benchmark" in st.session_state:
            result,env = st.session_state.benchmark
            st.caption(env)
            table(result)


def run():
    st.set_page_config(page_title="EduPath · Analitik pembelajaran",layout="wide")
    st.markdown("<style>h1,h2,h3{color:#172f50;letter-spacing:-.025em} h1{font-size:2rem} "
                "section[aria-label='Sidebar']{border-right:1px solid #dbe3eb}</style>",unsafe_allow_html=True)
    st.sidebar.title(":material/menu_book: EduPath")
    st.sidebar.caption("Analitik pembelajaran")
    if "next_page" in st.session_state:
        st.session_state.navigation = st.session_state.pop("next_page")
    page = st.sidebar.radio("Navigasi",PAGES,key="navigation")
    st.title(page)
    try:
        initialize()
        with closing(connect()) as conn:
            workspace(conn,page)
    except sqlite3.Error:
        st.error("Basis data tidak dapat diakses. Periksa izin folder data atau coba kembali.")
