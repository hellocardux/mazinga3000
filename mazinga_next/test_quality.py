import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from PySide6.QtCore import QSettings
from engine import MazingaEngine
from mazinga_next.dataset import load_dataset
from mazinga_next.planning import calculate_plan, export_plan
from mazinga_next.network import analyze
from mazinga_next.system import SystemController

class QualityTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.mapping=self.root/"mapping.xlsx"
        self.report=self.root/"report.xlsx"
        pd.DataFrame({"Nation":["Italy"],"Language":["Italian"]}).to_excel(self.mapping,index=False)
        pd.DataFrame([
            ["Europe","EMEA","Italy",1,"Synthetic","Sales","D1","Demo","Pending"],
            ["Europe","EMEA","Italy",1,"Synthetic","Service","D1","Demo","Pending"],
            ["Europe","EMEA","Italy",2,"Synthetic","Service","D1","Demo","Completed"]
        ],columns=["Area","Region","Nation","User ID","Fullname","Role Description","Dealer Code","Dealer Name","Course A"]).to_excel(self.report,index=False)
    def test_import_and_legacy(self):
        engine,s=load_dataset(str(self.report),str(self.mapping),0,1,"I","I")
        self.assertEqual((s["population"],s["gaps"],s["courses"]),(2,1,1))
        legacy=MazingaEngine()
        legacy.mapping_path=str(self.mapping)
        legacy.load_mapping_engine()
        legacy.load_report_data(str(self.report),0,1,"I","I")
        pd.testing.assert_frame_equal(engine.df,legacy.df)
        _,p=calculate_plan(engine,["Course A"],[],[],12)
        self.assertEqual(p["assignments"],1)
        _,n=analyze(engine,["Service"],[],[],80)
        self.assertEqual(n["population"],2)
    def test_invalid_columns(self):
        with self.assertRaises(ValueError):
            load_dataset(str(self.report),str(self.mapping),0,1,"XFE","AUTO")
    def test_corrupt_workbook(self):
        self.report.write_text("not an Excel file")
        with self.assertRaises(Exception):
            load_dataset(str(self.report),str(self.mapping),0,1,"I","I")
    def test_atomic_export_failure(self):
        path=self.root/"existing.xlsx"
        path.write_bytes(b"original")
        with patch("mazinga_next.planning.write_class_planner_workbook",side_effect=OSError("disk failure")):
            with self.assertRaises(OSError): export_plan(path,[])
        self.assertEqual(path.read_bytes(),b"original")
        self.assertEqual(list(self.root.glob("*.xlsx")), [p for p in self.root.glob("*.xlsx") if p.name in ("existing.xlsx","report.xlsx","mapping.xlsx")])
    def test_corrupt_history(self):
        settings=QSettings(str(self.root/"settings.ini"),QSettings.Format.IniFormat)
        settings.setValue("reports",'[{"name":"broken"}]')
        c=SystemController(settings)
        self.assertEqual(c.reports,[])
        self.assertTrue(c.error)
    def test_invalid_capacity(self):
        engine=MazingaEngine()
        with self.assertRaises(ValueError): calculate_plan(engine,["A"],[],[],0)
        with self.assertRaises(ValueError): analyze(engine,["Sales"],[],[],0)

if __name__=="__main__": unittest.main()
