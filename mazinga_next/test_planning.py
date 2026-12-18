import tempfile
import unittest
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from engine import MazingaEngine
from mazinga_next.planning import calculate_plan, export_plan

class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.engine = MazingaEngine()
        self.engine.df = pd.DataFrame([
            {"User ID":uid,"Course":course,"Area":"Europe","Region":"EMEA",
             "Nation":"Italy","Language":"Italian","Fullname":"Synthetic",
             "Role Description":"Sales","Dealer Code":"D1","Dealer Name":"Demo"}
            for uid,course in [("1","A"),("1","A"),("2","A"),("1","B")]
        ])
    def test_counts(self):
        plans, summary = calculate_plan(self.engine, ["A","B"], [], [], 1)
        self.assertEqual((summary["unique"],summary["assignments"],summary["sessions"]),(2,3,3))
        for p in plans:
            self.assertEqual((p["total_users"],p["num_classes"]),self.engine.calculate_classes(p["course"],max_users=1))
    def test_filters(self):
        _, summary = calculate_plan(self.engine, ["A"], ["EMEA","(Area) Europe"], ["Italian"], 12)
        self.assertEqual(summary["assignments"],2)
        _, summary = calculate_plan(self.engine, ["A"], [], ["English"], 12)
        self.assertEqual(summary["assignments"],0)
    def test_export(self):
        plans,_ = calculate_plan(self.engine, ["A","B"], [], [], 12)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"plan.xlsx"
            export_plan(path,plans)
            wb=load_workbook(path)
            try:
                self.assertEqual(wb.sheetnames,["Summary","A","B"])
                self.assertEqual(wb["A"].max_row,5)
                self.assertEqual(wb["B"].max_row,4)
            finally: wb.close()

if __name__ == "__main__": unittest.main()
