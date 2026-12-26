"""Antarmuka lokal untuk instalasi Windows dengan Flask dan Pandas tersedia."""
from contextlib import closing
from datetime import date
from uuid import uuid4
import secrets
import sqlite3
import threading
import webbrowser

import pandas as pd
from flask import Flask, Response, abort, flash, redirect, render_template, request, session, url_for

from .analytics import calculate_mastery, class_summary, filtered, normalize_scores
from .benchmark import measure
from .config import DATABASE, FIELDS, ROOT, STATUS
from .db import add_student, connect, context, initialize, reset_demo, save
from .demo_data import demo_rows
from .export import export_csv
from .recommender import recommend
from .report import make_pdf
from .validation import read_csv

PAGES = {"beranda":"Beranda", "dashboard":"Dashboard Analytics", "data":"Manajemen Data",
         "siswa":"Analisis Siswa", "rekomendasi":"Rekomendasi Pembelajaran", "kelas":"Analisis Kelas",
         "katalog":"Katalog Materi", "riwayat":"Riwayat Evaluasi", "ekspor":"Ekspor dan Laporan",
         "tentang":"Tentang Aplikasi"}
LABELS = dict(student_id="ID siswa", display_name="Siswa", class_name="Kelas", topic_id="ID topik",
              title="Topik", mastery="Penguasaan", count="Evaluasi", evidence="Bukti", status="Kategori",
              priority="Prioritas", prerequisite="Prasyarat", state="Rencana", material_id="ID materi",
              material="Materi", reason="Alasan", duration_min="Menit", goal="Tujuan", content="Contoh",
              exercise="Latihan", target="Target", students="Siswa dinilai", evaluated_on="Tanggal",
              normalized_score="Nilai normalisasi", evaluation_id="ID evaluasi", score="Nilai",
              max_score="Maksimum", origin="Sumber data")


def table(frame):
    return frame.rename(columns=LABELS).to_html(index=False, na_rep="Belum dinilai", border=0,
                                                float_format=lambda x:f"{x:.2f}",escape=True)


def download(data, filename):
    return Response(data, mimetype="text/csv", headers={"Content-Disposition":f'attachment; filename="{filename}"'})


def create_app(path=DATABASE):
    initialize(path)
    app = Flask(__name__)
    app.secret_key = secrets.token_bytes(32)
    app.config["MAX_CONTENT_LENGTH"] = 10_100_000
    # Aplikasi satu operator. Hanya unggahan terakhir disimpan sementara di memori.
    pending = {}
    @app.before_request
    def check_form():
        if "token" not in session:
            session["token"] = secrets.token_urlsafe()
        if request.method == "POST" and not secrets.compare_digest(session["token"],request.form.get("token","")):
            abort(403)

    @app.errorhandler(413)
    def too_large(error):
        return "Ukuran CSV melebihi batas 10 MB.",413

    @app.route("/data", methods=["GET","POST"])
    def manage():
        token = session["token"]
        tab = request.values.get("tab","contoh")
        action = request.form.get("action")
        with closing(connect(path)) as conn:
            students = conn.execute("SELECT student_id,display_name FROM students ORDER BY student_id").fetchall()
            topics = conn.execute("SELECT topic_id,title FROM topics ORDER BY topic_id").fetchall()
            raw = pending.get(token)
            if request.args.get("file") == "demo":
                return download(export_csv(pd.DataFrame(demo_rows(),columns=FIELDS)),"DATA_SIMULASI.csv")
            if request.args.get("file") == "template":
                return download((ROOT/"EduPath_Template_Evaluasi.csv").read_bytes(),"DATA_SIMULASI_template.csv")
            if request.args.get("file") == "kosong":
                return download(export_csv(pd.DataFrame(columns=FIELDS)),"template.csv")
            if action == "preview":
                file = request.files.get("csv")
                pending.clear()
                raw = file.read() if file else b""
                pending[token] = raw
            result = read_csv(raw,*context(conn)) if raw is not None and tab=="unggah" else None
            if request.args.get("file")=="kesalahan" and result:
                return download(export_csv(pd.DataFrame(result.errors)),"kesalahan.csv")
            if action in ("demo","simpan","manual"):
                if action=="demo":
                    done = save(conn,demo_rows(),"DATA SIMULASI")
                elif action=="manual":
                    row = [uuid4().hex,*[request.form.get(k,"") for k in FIELDS[1:]]]
                    done = save(conn,[row],"Input manual")
                elif result and not result.errors:
                    done = save(conn,result.rows,"Impor CSV")
                    done.duplicates += result.duplicates
                    pending.pop(token,None)
                else:
                    abort(400)
                if done.errors:
                    flash(done.errors[0]["Alasan"])
                else:
                    flash(f"Tersimpan {len(done.rows)} evaluasi. Duplikat dilewati {done.duplicates}.")
                return redirect(url_for("manage",tab=tab))
            if action=="reset" and request.form.get("konfirmasi"):
                flash(f"{reset_demo(conn)} evaluasi contoh dihapus.")
                return redirect(url_for("manage"))
            if action=="siswa":
                try:
                    add_student(conn,*[request.form.get(k,"") for k in ("sid","nama","kelas")])
                    flash("Siswa terdaftar.")
                except (ValueError,sqlite3.IntegrityError):
                    flash("Isi ketiga kolom dan gunakan ID yang unik.")
                return redirect(url_for("manage",tab=tab))
            return render_template("local.html",page="data",pages=PAGES,students=students,topics=topics,
                tab=tab,today=date.today(),result=result,
                preview=table(pd.DataFrame(result.preview)) if result and result.preview else "",
                errors=table(pd.DataFrame(result.errors)) if result and result.errors else "",
                demo_preview=table(pd.DataFrame(demo_rows()[:10],columns=FIELDS)))

    @app.get("/")
    @app.get("/<page>")
    def page_view(page="beranda"):
        if page not in PAGES:
            abort(404)
        with closing(connect(path)) as conn:
            students,topics,materials,evals = [pd.read_sql_query("SELECT * FROM "+t,conn) for t in
                                               ("students","topics","materials","evaluations")]
        args=request.args
        group,sid=args.get("kelas",""),args.get("siswa","")
        roster=students if not group else students.loc[students.class_name==group]
        ids=list(roster.student_id)
        if sid not in ids:
            sid=ids[0] if ids and page in ("siswa","rekomendasi") else ""
        default_start=evals.evaluated_on.min() if len(evals) else date.today().isoformat()
        def valid_date(value, fallback):
            try:
                return date.fromisoformat(value).isoformat() if value else fallback
            except ValueError:
                return fallback
        start=valid_date(args.get("awal"),default_start)
        end=valid_date(args.get("akhir"),date.today().isoformat())
        if sid:
            roster=roster.loc[roster.student_id==sid]
        n=normalize_scores(filtered(evals,roster.student_id,start,end))
        m=calculate_mastery(n,roster,topics)
        rec=recommend(m,topics,materials)
        summary=class_summary(m)
        source=", ".join(sorted(n.origin.unique())) or "Belum ada evaluasi"
        kind=args.get("unduh")
        outputs={"Analisis":m,"Rekomendasi":rec,"Riwayat":n}
        if page=="ekspor" and kind in outputs:
            return download(export_csv(outputs[kind].assign(sumber_filter=source)),kind+".csv")
        if page=="ekspor" and args.get("unduh")=="PDF":
            return Response(make_pdf(m,rec,n,group=group,student=sid,start=start,end=end,source=source),
                            mimetype="application/pdf",headers={"Content-Disposition":
                            'attachment; filename="EduPath_Laporan.pdf"'})
        assessed=m.dropna(subset=["mastery"])
        avg=assessed.groupby("student_id").mastery.mean().mean()
        metrics=[("Siswa",len(roster)),("Evaluasi",len(n)),("Penguasaan",f"{avg:.1f}" if len(assessed) else "Belum dinilai"),
                 ("Ketuntasan",f"{100*(assessed.mastery>=75).mean():.1f}%" if len(assessed) else "Belum dinilai"),
                 ("Perlu penguatan",sum(assessed.mastery<75))]
        active=rec[rec.state=="Aktif"].head(3).to_dict("records") if len(rec) and sid else []
        student_links=students.loc[students.student_id.isin(ids)].to_dict("records")
        student_summaries=[]
        for student in student_links:
            rows=m.loc[m.student_id==student["student_id"]]
            scored=rows.mastery.dropna()
            student_summaries.append({**student,"average":round(scored.mean(),1) if len(scored) else None,
                                      "assessed":len(scored),"total":len(rows)})
        slices=[]
        palette=["#db6b65","#e5a846","#40a783","#a9b8c5"]
        counts=m.status.value_counts().reindex(STATUS,fill_value=0)
        cursor=0
        for label,count,color in zip(STATUS,counts,palette):
            share=100*int(count)/len(m) if len(m) else 0
            slices.append({"label":label,"count":int(count),"color":color,"start":cursor,"end":cursor+share})
            cursor+=share
        donut="conic-gradient("+", ".join(f"{s['color']} {s['start']:.3f}% {s['end']:.3f}%" for s in slices)+")" if len(m) else "#e6edf1"
        trend=n.groupby("evaluated_on").normalized_score.mean().items()
        benchmark,env=measure(students,topics) if page=="ekspor" and args.get("ukur") else (None,"")
        catalog=materials.loc[(materials.topic_id==args.get("topik","T01")) & (materials.level==args.get("level","remedial"))]
        return render_template("local.html",page=page,pages=PAGES,metrics=metrics,classes=sorted(students.class_name.unique()),
            start=start,end=end,ids=ids,sid=sid,group=group,source=source,topics=topics.to_dict("records"),
            bars=summary.to_dict("records"),trend=list(trend),active=active,coverage=f"{len(assessed)} / {len(m)}",
            student_summaries=student_summaries,slices=slices,donut=donut,
            student_plan=rec.to_dict("records") if sid and len(rec) else [],
            distribution=m.status.value_counts().reindex(STATUS,fill_value=0).items(),
            heat=m.pivot(index="student_id",columns="topic_id",values="mastery"),catalog=catalog.to_dict("records"),
            detail=table({"kelas":summary,"siswa":m,"rekomendasi":rec,"riwayat":n}.get(page,pd.DataFrame())),
            benchmark=table(benchmark) if benchmark is not None else "",env=env, outputs=outputs.keys())
    return app


def run():
    from werkzeug.serving import make_server
    server=make_server("127.0.0.1",0,create_app())
    address=f"http://127.0.0.1:{server.server_port}"
    print(f"EduPath tersedia di {address}. Tekan Ctrl+C untuk berhenti.",flush=True)
    threading.Timer(0.7,lambda:webbrowser.open(address)).start()
    server.serve_forever()
