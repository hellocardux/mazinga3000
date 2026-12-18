import tempfile
import unittest
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from mazinga_next.export_info import snapshot, selection
from mazinga_next.planning import export_plan
from mazinga_next.network import export_network

class ExportInfoTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"report.xlsx"
        self.source=dict(report="private/report.xlsx",mapping="private/map.xlsx",sheet="Certification",header=4,first="K",last="AUTO",loaded="2026-12-18T13:00:00+01:00")
    def check(self,kind):
        wb=load_workbook(self.path)
        try:
            self.assertEqual(wb.sheetnames[-1],"Export_Info")
            rows={a.value:b.value for a,b in wb["Export_Info"].iter_rows(min_col=1,max_col=2)}
            self.assertEqual(rows["Report type"],kind)
            self.assertEqual(rows["Training Gap Report"],"report.xlsx")
            self.assertEqual(rows["Reference Mapping"],"map.xlsx")
            self.assertEqual(rows["Source worksheet"],"Certification")
            self.assertEqual(rows["Header row"],4)
            self.assertTrue(rows["Export date"])
            self.assertTrue(rows["Export time"])
            return rows,wb.sheetnames
        finally: wb.close()
    def test_class(self):
        meta=snapshot(self.source,{"Geography":selection([]),"Selected courses":"Export_Info","Max users per class":12})
        self.source["report"]="other.xlsx"
        export_plan(self.path,[dict(course="Export_Info",detail=pd.DataFrame(),summary=pd.DataFrame(),total_users=0)],meta,{"Estimated classes":0},"=literal")
        rows,names=self.check("Class Planning")
        self.assertEqual(rows["Geography"],"All")
        self.assertEqual(rows["Author"],"=literal")
        self.assertEqual(rows["Estimated classes"],0)
        self.assertEqual(names,["Summary","Export_Info (2)","Export_Info"])
        wb=load_workbook(self.path)
        try:
            self.assertEqual(wb["Summary"]["A3"].hyperlink.target,"#'Export_Info (2)'!A1")
            self.assertEqual(wb["Export_Info"]["B7"].data_type,"s")
        finally: wb.close()
    def test_network(self):
        meta=snapshot(self.source,{"Selected roles":selection(["Sales","Service"]),"Regions":"All"})
        export_network(self.path,[pd.DataFrame({"Example":[1]}) for _ in range(4)],meta,{"Population analyzed":1},"Product")
        rows,names=self.check("Network Analysis")
        self.assertEqual(rows["Selected roles"],"Sales\nService")
        self.assertEqual(rows["Population analyzed"],1)
        self.assertEqual(rows["Course name (filename only)"],"Product")
        self.assertEqual(names,["Summary","By_Language","By_Area","User_List","Export_Info"])
