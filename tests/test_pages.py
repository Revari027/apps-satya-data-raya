import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit belum terpasang")
class PageTests(unittest.TestCase):
    def test_navigation_and_data_entry(self):
        from streamlit.testing.v1 import AppTest
        from edupath.config import ROOT
        from edupath.db import connect, initialize
        from edupath.views import PAGES
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"demo.db"
            with patch("edupath.views.initialize",lambda:initialize(path)), patch("edupath.views.connect",lambda:connect(path)):
                app = AppTest.from_file(str(ROOT/"EduPath_Satya_Irvani_Rasya.py"),default_timeout=30).run()
                for page in [*PAGES,PAGES[2]]:
                    app.sidebar.radio[0].set_value(page).run()
                    self.assertFalse(list(app.exception),page)
                next(b for b in app.button if b.label=="Muat Dataset Contoh").click().run()
                next(b for b in app.button if b.label=="Simpan evaluasi").click().run()
                conn = connect(path)
                try:
                    self.assertEqual(conn.execute("SELECT count(*) FROM evaluations").fetchone()[0],541)
                finally:
                    conn.close()
                for page in PAGES:
                    app.sidebar.radio[0].set_value(page).run()
                    self.assertFalse(list(app.exception),page)
