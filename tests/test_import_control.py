import importlib.util
from pathlib import Path
import unittest
spec = importlib.util.spec_from_file_location("import_control", Path(__file__).resolve().parents[1] / "custom_components/sungrow_grid_pid/import_control.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
class ImportTests(unittest.TestCase):
    def test_incremental(self):
        f=module.next_limit
        self.assertEqual(f(18000,15000,500,0,0,0,25000,10),3000)
        self.assertEqual(f(16000,15000,500,3000,0,0,25000,10),4000)
        self.assertEqual(f(13000,15000,500,4000,0,0,25000,10),2000)
    def test_band_and_bounds(self):
        f=module.next_limit
        self.assertEqual(f(15500,15000,500,3000,0,0,25000,10),3000)
        self.assertEqual(f(1000,15000,500,3000,1000,0,25000,10),1000)
        self.assertEqual(f(25000,15000,500,24000,0,0,25000,10),25000)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            module.next_limit(float("nan"),15000,500,0,0,0,25000,10)

    def test_minimum_ten_watts(self):
        f=module.next_limit
        self.assertEqual(f(490,15000,1000,10,10,10,25000,10),10)
        self.assertEqual(f(490,15000,1000,3000,10,10,25000,10),10)
        self.assertEqual(f(18000,15000,1000,10,10,10,25000,10),3010)
        self.assertEqual(f(25000,15000,1000,25000,10,10,25000,10),25000)
