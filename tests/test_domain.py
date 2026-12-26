import io
import unittest
import pandas as pd
from edupath.analytics import *
from edupath.config import FIELDS
from edupath.demo_data import masters
from edupath.export import export_csv
from edupath.recommender import recommend, chains


class DomainTests(unittest.TestCase):
    def setUp(self):
        students,topics,materials = masters()
        self.s = pd.DataFrame(students[:1],columns=["student_id","display_name","class_name"])
        self.t = pd.DataFrame(topics,columns=["topic_id","title","subject","prerequisite_id"])
        self.c = pd.DataFrame(materials,columns="material_id topic_id level title goal content exercise target duration_min source".split())
        self.e = pd.DataFrame([("1","S001","T01","2026-12-01",6,10),("2","S001","T01","2026-12-08",70,100),
                               ("3","S001","T02","2026-12-08",8,10)],columns=FIELDS)

    def mastery(self):
        return calculate_mastery(normalize_scores(self.e),self.s,self.t)

    def test_example(self):
        m = self.mastery()
        plan = recommend(m,self.t,self.c)
        self.assertEqual(plan.topic_id[:2].tolist(),["T01","T02"])
        self.assertEqual(plan.priority[:2].tolist(),[28,36])
        self.assertEqual(plan.mastery[:2].tolist(),[65,80])
        self.assertEqual(plan.evidence[1],"Bukti terbatas")
        self.assertTrue(plan.loc[plan.state=="Asesmen diagnostik","priority"].isna().all())
        self.e.loc[len(self.e)] = ("4","S001","T01","2026-12-15",100,100)
        self.assertAlmostEqual(self.mastery().mastery[0],76.6666667)
        self.assertEqual(self.mastery().status[0],STATUS[1])

    def test_boundaries(self):
        self.assertEqual([classify(v) for v in [0,74.99,75,89.99,90,100,None]],
                         [STATUS[i] for i in [0,0,1,1,2,2,3]])

    def test_prerequisites(self):
        m = self.mastery()
        m["mastery"] = [95,60,98,98,96,96]
        m["status"] = m.mastery.map(classify)
        plan = recommend(m,self.t,self.c.iloc[:0]).set_index("topic_id")
        self.assertEqual(plan.loc["T05","state"],"Tertunda")
        self.assertIn("T02",plan.loc["T05","prerequisite"])
        self.assertEqual(plan.loc["T05","material"],"Materi belum tersedia")
        self.assertLess(list(plan.index).index("T05"),list(plan.index).index("T06"))
        m.loc[1,"mastery"] = float("nan")
        self.assertEqual(recommend(m,self.t,self.c).set_index("topic_id").loc["T05","state"],"Tertunda")
        self.t.loc[1,"prerequisite_id"] = "T05"
        with self.assertRaises(ValueError):
            chains(self.t)

    def test_empty(self):
        self.e = self.e.iloc[:0]
        m = self.mastery()
        self.assertEqual(len(m),6)
        self.assertTrue(m.mastery.isna().all())
        self.assertEqual(set(recommend(m,self.t,self.c).state),{"Asesmen diagnostik"})

    def test_class_equal_weights(self):
        other = self.s.copy()
        other.student_id = "S002"
        self.s = pd.concat([self.s,other])
        self.e.loc[len(self.e)] = ("4","S002","T01","2026-12-15",100,100)
        self.assertEqual(class_summary(self.mastery()).iloc[0].mastery,82.5)

    def test_export_filter(self):
        frame = filtered(self.e,["S001"],"2026-12-08","2026-12-08")
        result = pd.read_csv(io.BytesIO(export_csv(frame.assign(test="=A1"))),dtype={"evaluation_id":str})
        self.assertEqual(result.evaluation_id.tolist(),["2","3"])
        self.assertEqual(result.test.tolist(),["'=A1"]*2)
        self.assertEqual(result.score.tolist(),[70,8])
