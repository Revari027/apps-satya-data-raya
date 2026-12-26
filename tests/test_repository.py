import sqlite3
import tempfile
import unittest
from pathlib import Path
from edupath.config import FIELDS, ROOT
from edupath.db import initialize, connect, context, save, add_student, reset_demo
from edupath.demo_data import demo_rows
from edupath.validation import read_csv


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"test.db"
        initialize(self.path)
        self.conn = connect(self.path)
        self.addCleanup(self.conn.close)
        self.row = ("E001","S001","T01","2026-12-01",6,10)

    def test_initialization(self):
        initialize(self.path)
        for table,n in [("students",30),("topics",6),("materials",18),("evaluations",0)]:
            self.assertEqual(self.conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0],n)
        self.assertEqual(self.conn.execute("PRAGMA foreign_keys").fetchone()[0],1)

    def test_demo(self):
        rows = demo_rows()
        self.assertEqual(rows,demo_rows())
        self.assertEqual(len(save(self.conn,rows,"DATA SIMULASI").rows),540)
        self.assertEqual(save(self.conn,rows,"DATA SIMULASI").duplicates,540)
        save(self.conn,[self.row],"Manual")
        self.assertEqual(reset_demo(self.conn),540)
        with connect(self.path) as reopened:
            self.assertEqual(reopened.execute("SELECT evaluation_id FROM evaluations").fetchall(),[("E001",)])
        reopened.close()

    def test_batch(self):
        for i,x in [(0,""),(1,"Tidak dikenal"),(2,"T99"),(3,"2099-01-01"),(3,"2026-02-30"),
                    (4,-1),(4,11),(4,"nan"),(4,"inf"),(5,0),(5,-1)]:
            with self.subTest(column=i,value=x):
                row = list(self.row)
                row[i] = x
                result = save(self.conn,[self.row,row],"Manual")
                self.assertTrue(result.errors)
                self.assertEqual(context(self.conn)[2],{})

    def test_duplicates_conflict(self):
        result = save(self.conn,[self.row,self.row],"Manual")
        self.assertEqual(result.duplicates,1)
        different = (*self.row[:4],0,10)
        result = save(self.conn,[("E002",*self.row[1:]),different],"Manual")
        self.assertEqual(result.conflicts,1)
        self.assertEqual(len(context(self.conn)[2]),1)

    def test_sql_rollback(self):
        self.conn.execute("CREATE TRIGGER fail BEFORE INSERT ON evaluations WHEN NEW.evaluation_id='E002' BEGIN SELECT RAISE(ABORT,'gagal'); END;")
        with self.assertRaises(sqlite3.IntegrityError):
            save(self.conn,[self.row,("E002",*self.row[1:])],"Manual")
        self.assertFalse(context(self.conn)[2])

    def test_csv(self):
        ctx = context(self.conn)
        raw = (ROOT/"EduPath_Template_Evaluasi.csv").read_bytes()
        result = read_csv(raw,*ctx)
        self.assertFalse(result.errors)
        self.assertEqual(len(result.rows),540)
        self.assertEqual(len(result.preview),10)
        for data in [b"",b"x"*10_000_001,b"a,a\n",b"\xff",",".join(FIELDS).encode()]:
            self.assertTrue(read_csv(data,*ctx).errors)
        raw = (",".join(FIELDS)+"\n001,S001,T01,2026-12-01,0,10").encode("utf-8-sig")
        self.assertEqual(read_csv(raw,*ctx).rows[0][0],"001")

    def test_student(self):
        add_student(self.conn," 001 ","A","X")
        self.assertIn("001",context(self.conn)[0])
        with self.assertRaises(sqlite3.IntegrityError):
            add_student(self.conn,"001","A","X")
