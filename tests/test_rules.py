import unittest,sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import lagadha_rules as r
class RuleTests(unittest.TestCase):
    def test_units(self):
        self.assertEqual(r.metrology(1,'tithi','bhaga'),122)
        self.assertEqual(r.metrology(1,'lunar_nak','kala'),610)
        self.assertEqual(r.metrology(1,'nadika','kala'),F(201,20))
    def test_printed_examples(self):
        self.assertEqual(r.parvarasi(3,9,1),93)
        self.assertEqual(r.parvan_end(37)['bhaga'],6)
        self.assertEqual(r.bhamsa(93),(31,93))
        self.assertEqual(r.navaka(93)['rising_parts'],31)
        self.assertEqual(r.javadi(31),'Vishakha')
        self.assertEqual(r.javadi(93),'Bharani')
        self.assertEqual(r.bhadanakala(93)['shortcut_kala'],447)
        self.assertEqual(r.daily_bhadana(93,8)['shortcut_kala'],503)
        self.assertEqual(r.tithi_end_parts(93,8),46)
        self.assertEqual(r.seasonal_remainder(93),31)
        self.assertEqual(r.daylight(r.event('parvan',93)),15)
    def test_all_parvans(self):
        for p in range(125):
            x=r.exact_positions(p)
            self.assertEqual(r.bhamsa(p),(x['sun_amsa'],x['moon_amsa']))
            self.assertEqual(r.javadi(r.bhamsa(p)[0]),x['sun_nak'])
            self.assertEqual(r.javadi(r.bhamsa(p)[1]),x['moon_nak'])
            self.assertEqual(r.parvan_end(p)['bhaga'],124*(x['instant']%1))
            for t in range(15):
                z=r.exact_positions(p,t)
                self.assertEqual(r.tithi_end_parts(p,t),124*(z['instant']%1))
                self.assertEqual(r.solar_nak_start(p,t),r.event('sun_nak',int(z['sun_sector'])))
    def test_special_days(self):
        self.assertEqual([r.viṣuva(i)['ending_tithi_30'] for i in range(1,11)],[3,9,15,21,27]*2)
        self.assertEqual([r.state(i*183)['tithi_30'] for i in range(10)],[1,7,13,19,25]*2)
        self.assertEqual(r.sidereal_correction(183)['exact_parts'],62)
        self.assertEqual(r.sidereal_correction(366)['shortcut_parts'],124)
        self.assertEqual(len(r.complete_extra_months(0,1830)),2)
        self.assertIsNone(r.corrected_clock(1830,True))
        self.assertEqual(r.corrected_clock(1831,True),1830)
        self.assertIsNone(r.upavasatha(29,None))
