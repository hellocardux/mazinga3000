import tempfile
import unittest
from pathlib import Path
from PySide6.QtCore import QSettings
from mazinga_next.system import SystemController

class SystemTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
    def controller(self):
        return SystemController(QSettings(str(self.root/"settings.ini"),QSettings.Format.IniFormat))
    def test_history(self):
        c=self.controller()
        p=self.root/"report.xlsx"
        p.touch()
        c.record(str(p),"Class Planning")
        c.record(str(p),"Class Planning")
        other=self.controller()
        self.assertEqual(len(other.reports),1)
        self.assertTrue(other.reports[0]["exists"])
        p.unlink()
        self.assertFalse(other.reports[0]["exists"])
    def test_remove_preserves_file(self):
        c=self.controller()
        p=self.root/"network.xlsx"
        p.touch()
        c.record(str(p),"Network Analysis")
        c.remove(str(p.resolve()))
        self.assertTrue(p.exists())
        self.assertEqual(self.controller().reports,[])
    def test_preferences(self):
        c=self.controller()
        c.save(str(self.root),16,90,5,"L","Z")
        self.assertFalse(c.error)
        self.assertEqual(self.controller().preferences["classCapacity"],16)
        self.assertEqual(self.controller().preferences["last"],"Z")
    def test_invalid_preferences(self):
        c=self.controller()
        c.save(str(self.root),12,80,4,"Z","K")
        self.assertTrue(c.error)
        self.assertEqual(c.preferences["first"],"K")

if __name__=="__main__": unittest.main()
