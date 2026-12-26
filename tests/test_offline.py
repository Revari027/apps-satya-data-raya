import io
import tempfile
import unittest
from pathlib import Path

from edupath.config import FIELDS
from importlib.util import find_spec

if find_spec("flask"):
    from edupath.offline import create_app, PAGES


@unittest.skipUnless(find_spec("flask"), "Flask belum terpasang")
class LocalAppTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        app = create_app(Path(temp.name)/"uji.db")
        app.testing = True
        self.client = app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as state:
            self.token = state["token"]

    def post(self, action, **fields):
        return self.client.post("/data",data=dict(token=self.token,action=action,**fields),follow_redirects=True)

    def test_pages_and_demo(self):
        for _ in range(2):
            for page in PAGES:
                with self.subTest(page=page):
                    self.assertEqual(self.client.get("/"+page).status_code,200)
            self.assertEqual(self.post("demo").status_code,200)
        raw = self.client.get("/ekspor?unduh=Riwayat").data
        self.assertEqual(len(raw.splitlines()),541)
        self.assertIn(b"DATA SIMULASI",raw)
        self.assertIn(b"Median",self.client.get("/ekspor?ukur=1").data)
        self.assertEqual(self.post("reset",konfirmasi="on").status_code,200)
        self.assertEqual(len(self.client.get("/ekspor?unduh=Riwayat").data.splitlines()),1)

    def test_input_and_import(self):
        self.post("siswa",sid="X1",nama="Siswa uji",kelas="Uji")
        self.post("manual",student_id="X1",topic_id="T01",evaluated_on="2026-12-01",score="6",max_score="10")
        content=(",".join(FIELDS)+"\nIMP,X1,T01,2026-12-08,70,100\n").encode()
        preview=self.post("preview",tab="unggah",csv=(io.BytesIO(content),"uji.csv"))
        self.assertIn(b"Konfirmasi dan simpan",preview.data)
        self.post("simpan",tab="unggah")
        self.assertIn(b"65.00",self.client.get("/rekomendasi?siswa=X1").data)
        self.assertEqual(len(self.client.get("/ekspor?siswa=X1&unduh=Riwayat").data.splitlines()),3)
        self.assertEqual(self.client.post("/data",data={"action":"reset"}).status_code,403)

    def test_filtered_pages_and_student_detail(self):
        self.post("demo")
        for route in ("dashboard", "siswa", "rekomendasi", "kelas", "riwayat", "ekspor"):
            for query in ("kelas=X-A&siswa=S001&awal=2026-12-01&akhir=2026-12-31",
                          "kelas=X-A&awal=2026-12-01&akhir=2026-12-31",
                          "siswa=tidak-ada&awal=invalid&akhir=invalid",
                          "kelas=tidak-ada&awal=2026-12-31&akhir=2026-12-01"):
                with self.subTest(route=route,query=query):
                    self.assertEqual(self.client.get(f"/{route}?{query}").status_code,200)
        detail=self.client.get("/siswa?kelas=X-A&siswa=S001&awal=2026-12-01&akhir=2026-12-31").data
        self.assertIn(b"Rencana terperinci",detail)
        self.assertIn(b"Prasyarat:",detail)
        self.assertIn(b"siswa=S001",detail)
        pdf=self.client.get("/ekspor?kelas=X-A&siswa=S001&awal=2026-12-01&akhir=2026-12-31&unduh=PDF")
        self.assertEqual(pdf.status_code,200)
        self.assertEqual(pdf.mimetype,"application/pdf")
        self.assertTrue(pdf.data.startswith(b"%PDF-"))
        self.assertGreater(len(pdf.data),10000)

    def test_chart_controls_export_icons_and_clean_text(self):
        self.post("demo")
        dashboard=self.client.get("/dashboard")
        self.assertEqual(dashboard.status_code,200)
        for marker in (b"data-sort-bars",b"data-trend-point",b"data-legend-item"):
            self.assertIn(marker,dashboard.data)
        export=self.client.get("/ekspor")
        self.assertEqual(export.status_code,200)
        self.assertIn(b"unduh=PDF",export.data)
        self.assertEqual(export.data.count(b"Unduh CSV"),3)
        self.assertNotIn(b"\xc3\x82\xc2\xb7",dashboard.data)
        self.assertNotIn(b"\xc3\x82\xc2\xb7",export.data)
