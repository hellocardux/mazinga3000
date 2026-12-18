import tempfile
import unittest
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from engine import MazingaEngine
from mazinga_next.network import analyze, export_network

class NetworkTests(unittest.TestCase):
    def setUp(self):
        self.engine=MazingaEngine()
        self.engine.df_report=pd.DataFrame([
            dict(zip(["User ID","Role Description","Area","Region","Language"],row),
                 Nation="Italy",Fullname="Synthetic",**{"Dealer Code":"D1","Dealer Name":"Demo"})
            for row in [("1","Sales","Europe","EMEA","Italian"),
                        ("1","Service","Europe","EMEA","Italian"),
                        ("2","Service","Europe","EMEA","English"),
                        ("3","Service","Asia","APAC","English")]
        ])
    def test_multirole(self):
        tables,s=analyze(self.engine,["Service"],[],[],80)
        self.assertEqual(s["population"],3)
        expected=self.engine.calculate_role_distribution(["Service"],[],[],80)
        for actual,legacy in zip(tables,expected):
            pd.testing.assert_frame_equal(actual,legacy)
    def test_geography_and_capacity(self):
        _,s=analyze(self.engine,["Sales","Service"],["Europe"],["EMEA"],1)
        self.assertEqual(s["population"],2)
        self.assertEqual(s["language_sessions"],2)
        self.assertEqual(s["area_sessions"],2)
        self.assertEqual(sum(r["count"] for r in s["roles"]),2)
    def test_empty(self):
        tables,s=analyze(self.engine,["Unknown"],[],[],80)
        self.assertIsNone(tables)
        self.assertEqual(s["population"],0)
    def test_export(self):
        tables,_=analyze(self.engine,["Service"],[],[],80)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"network.xlsx"
            export_network(path,tables)
            wb=load_workbook(path)
            try:
                self.assertEqual(wb.sheetnames,["Summary","By_Language","By_Area","User_List"])
                self.assertEqual(wb["User_List"].max_row,4)
                for ws in wb: self.assertTrue(ws.auto_filter.ref)
            finally: wb.close()

if __name__=="__main__": unittest.main()
