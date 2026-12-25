import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import lagadha
class EngineTests(unittest.TestCase):
    def test_core(self):
        lagadha.tests()
    def test_exile(self):
        for length, total, four in [(4758,2167,761),(4764,2149,755)]:
            rows=lagadha.scan(length)
            self.assertEqual(len(rows),total)
            self.assertEqual(sum(r['internal_boundaries']==3 for r in rows),four)
