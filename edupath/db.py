import sqlite3
from contextlib import closing
from .config import DATABASE, FIELDS
from .demo_data import masters
from .validation import validate

SCHEMA = """
CREATE TABLE IF NOT EXISTS students(student_id TEXT PRIMARY KEY, display_name TEXT NOT NULL, class_name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS topics(topic_id TEXT PRIMARY KEY, title TEXT NOT NULL, subject TEXT NOT NULL, prerequisite_id TEXT REFERENCES topics);
CREATE TABLE IF NOT EXISTS materials(material_id TEXT PRIMARY KEY, topic_id TEXT NOT NULL REFERENCES topics,
level TEXT NOT NULL CHECK(level IN ('remedial','practice','enrichment')), title TEXT NOT NULL, goal TEXT NOT NULL,
content TEXT NOT NULL, exercise TEXT NOT NULL, target TEXT NOT NULL, duration_min INTEGER CHECK(duration_min>0), source TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS evaluations(evaluation_id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students,
topic_id TEXT NOT NULL REFERENCES topics, evaluated_on TEXT NOT NULL, score REAL NOT NULL CHECK(score>=0 AND score<=max_score),
max_score REAL NOT NULL CHECK(max_score>0), origin TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS evaluations_lookup ON evaluations(student_id,topic_id,evaluated_on);
"""


def connect(path=DATABASE):
    conn = sqlite3.connect(path, timeout=15)
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def initialize(path=DATABASE):
    with closing(connect(path)) as conn, conn:
        conn.executescript(SCHEMA)
        for table, rows in zip(("students", "topics", "materials"), masters()):
            placeholders = ",".join("?" for _ in rows[0])
            conn.executemany(f"INSERT OR IGNORE INTO {table} VALUES ({placeholders})", rows)


def context(conn):
    students = {r[0] for r in conn.execute("SELECT student_id FROM students")}
    topics = {r[0] for r in conn.execute("SELECT topic_id FROM topics")}
    existing = {r[0]: r for r in conn.execute("SELECT " + ",".join(FIELDS) + " FROM evaluations")}
    return students, topics, existing


def save(conn, rows, origin):
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        result = validate(enumerate(rows, 2), *context(conn))
        if not result.errors:
            conn.executemany("INSERT INTO evaluations VALUES (?,?,?,?,?,?,?)",
                             [(*row, origin) for row in result.rows])
    return result


def reset_demo(conn):
    with conn:
        return conn.execute("DELETE FROM evaluations WHERE origin='DATA SIMULASI'").rowcount


def add_student(conn, sid, name, group):
    fields = tuple(x.strip() for x in (sid, name, group))
    if not all(fields):
        raise ValueError("Isi seluruh kolom siswa.")
    with conn:
        conn.execute("INSERT INTO students VALUES (?,?,?)", fields)
