"""Laporan PDF terfilter dengan identitas dan nomor halaman."""
from datetime import datetime
from html import escape
from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .config import ROOT

NAVY = colors.HexColor("#10354a")
TEAL = colors.HexColor("#086963")
PALE = colors.HexColor("#e9f3f1")
LOGO = ROOT / "docs" / "bukti" / "logo-unj.png"


def value(item):
    if item is None or pd.isna(item):
        return "Belum dinilai"
    if isinstance(item, float):
        return f"{item:.1f}"
    return str(item)


def make_pdf(mastery, recommendations, history, *, group="", student="", start="", end="", source=""):
    """Buat laporan lengkap dari data yang sudah melalui filter antarmuka."""
    buffer = BytesIO()
    width, height = landscape(A4)
    doc = SimpleDocTemplate(buffer, pagesize=(width, height), leftMargin=18*mm,
                            rightMargin=18*mm, topMargin=29*mm, bottomMargin=18*mm,
                            title="Laporan Analitik Pembelajaran EduPath", author="EduPath")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
                              fontSize=17, leading=21, textColor=NAVY, alignment=TA_LEFT, spaceAfter=5))
    styles.add(ParagraphStyle(name="ReportSection", parent=styles["Heading2"], fontSize=11,
                              leading=14, textColor=NAVY, spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="ReportCell", fontName="Helvetica", fontSize=7, leading=9))
    styles.add(ParagraphStyle(name="ReportSmall", fontName="Helvetica", fontSize=8, leading=11,
                              textColor=colors.HexColor("#445967")))
    cell = styles["ReportCell"]
    story = [Paragraph("Laporan Analitik Pembelajaran", styles["ReportTitle"]),
             Paragraph("EduPath | Informatika | Universitas Negeri Jakarta", styles["ReportSmall"]), Spacer(1, 5*mm)]
    metadata = [("Tanggal dibuat", datetime.now().strftime("%d-%m-%Y %H:%M")),
                ("Kelas", group or "Semua kelas"), ("Siswa", student or "Semua siswa"),
                ("Periode", f"{start} s.d. {end}"), ("Sumber", source or "Belum ada evaluasi")]
    meta = Table([[Paragraph(f"<b>{escape(k)}</b>", cell), Paragraph(escape(v), cell)] for k,v in metadata],
                 colWidths=[33*mm, 160*mm], hAlign="LEFT")
    meta.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),PALE),
                              ("BOX",(0,0),(-1,-1),.5,colors.HexColor("#cbded9")),
                              ("VALIGN",(0,0),(-1,-1),"TOP"), ("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    story.extend([meta, Spacer(1,5*mm)])
    assessed = mastery.dropna(subset=["mastery"])
    average = assessed.groupby("student_id").mastery.mean().mean() if len(assessed) else float("nan")
    kpis = [("Siswa", mastery.student_id.nunique()), ("Evaluasi",len(history)),
            ("Rata-rata penguasaan", value(average)),
            ("Ketuntasan", f"{100*(assessed.mastery>=75).mean():.1f}%" if len(assessed) else "Belum dinilai"),
            ("Cakupan topik",f"{len(assessed)} / {len(mastery)}")]
    kpi = Table([[Paragraph(f"<b>{escape(str(k))}</b><br/>{escape(str(v))}",cell) for k,v in kpis]],
                colWidths=[(width-36*mm)/5]*5)
    kpi.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#f3f7f7")),
                             ("BOX",(0,0),(-1,-1),.5,colors.HexColor("#cbded9")),
                             ("TOPPADDING",(0,0),(-1,-1),9),("BOTTOMPADDING",(0,0),(-1,-1),9)]))
    story.append(kpi)

    def section(title, frame, columns):
        story.append(Paragraph(title, styles["ReportSection"]))
        if frame.empty:
            story.append(Paragraph("Tidak ada data sesuai filter.", styles["ReportSmall"]))
            return
        available = width-36*mm
        weights = [weight for _,_,weight in columns]
        widths = [available*w/sum(weights) for w in weights]
        rows = [[Paragraph(f"<b>{escape(label)}</b>",cell) for _,label,_ in columns]]
        for record in frame.to_dict("records"):
            rows.append([Paragraph(escape(value(record.get(key))),cell) for key,_,_ in columns])
        table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY),
                                  ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                                  ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f5f8f8")]),
                                  ("VALIGN",(0,0),(-1,-1),"TOP"),
                                  ("BOTTOMPADDING",(0,0),(-1,-1),5),
                                  ("LINEBELOW",(0,-1),(-1,-1),.4,colors.HexColor("#cbded9"))]))
        # Warna teks judul ditetapkan pada Paragraph agar tabel tetap terbaca pada semua renderer.
        for heading in rows[0]:
            heading.style = ParagraphStyle("ReportHeaderCell", parent=cell, textColor=colors.white)
        story.append(table)

    summary = (mastery.groupby(["topic_id","title"],as_index=False)
               .agg(mastery=("mastery","mean"),students=("mastery","count")))
    section("Ringkasan per topik",summary,[("topic_id","ID",1),("title","Topik",5),
                                           ("mastery","Rata-rata",2),("students","Siswa dinilai",2)])
    section("Penguasaan per siswa dan topik",mastery,[("student_id","ID siswa",1),
            ("display_name","Siswa",2),("title","Topik",3),("mastery","Nilai",1),
            ("status","Kategori",2),("count","Evaluasi",1)])
    section("Rekomendasi pembelajaran",recommendations,[("student_id","ID siswa",1),
            ("title","Topik",2),("state","Rencana",1.5),("material","Materi",2),
            ("prerequisite","Prasyarat",2),("reason","Alasan",3),("exercise","Latihan",3)])
    section("Riwayat evaluasi",history,[("evaluated_on","Tanggal",1.3),
            ("student_id","ID siswa",1.3),("topic_id","Topik",1),
            ("score","Nilai",1),("max_score","Maksimum",1),
            ("normalized_score","Normalisasi",1.4),("origin","Sumber",2)])
    story.append(Spacer(1,4*mm))
    story.append(Paragraph("Metode: nilai dinormalisasi ke skala 0-100. Penguasaan topik adalah rata-rata nilai evaluasi pada periode terpilih. Ketuntasan memakai ambang 75. Rekomendasi mempertimbangkan tingkat penguasaan dan prasyarat topik.",styles["ReportSmall"]))

    def decorate(canvas, document):
        canvas.saveState()
        if LOGO.exists():
            canvas.drawImage(str(LOGO),18*mm,height-23*mm,width=19*mm,height=19*mm,preserveAspectRatio=True,mask="auto")
        canvas.setFont("Helvetica-Bold",9)
        canvas.setFillColor(NAVY)
        canvas.drawString(41*mm,height-13*mm,"UNIVERSITAS NEGERI JAKARTA")
        canvas.setStrokeColor(TEAL)
        canvas.line(18*mm,height-26*mm,width-18*mm,height-26*mm)
        canvas.setFont("Helvetica",8)
        canvas.setFillColor(colors.HexColor("#526575"))
        canvas.drawString(18*mm,11*mm,"EduPath | Laporan analitik pembelajaran")
        canvas.drawRightString(width-18*mm,11*mm,f"Halaman {document.page}")
        canvas.restoreState()

    doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
    return buffer.getvalue()
