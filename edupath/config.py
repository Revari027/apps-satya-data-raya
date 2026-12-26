from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATABASE = DATA / "edupath.db"
FIELDS = "evaluation_id student_id topic_id evaluated_on score max_score".split()
PASS, HIGH = 75, 90
LEVELS = ["remedial", "practice", "enrichment"]
STATUS = ["Perlu penguatan", "Cukup menguasai", "Menguasai", "Belum dievaluasi"]
