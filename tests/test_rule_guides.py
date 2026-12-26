import json,sys,unittest
from fractions import Fraction as F
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import lagadha as c
import lagadha_rules as r
class RuleGuideTests(unittest.TestCase):
    def test_coverage_and_examples(self):
        d=json.loads((root/'docs/data/rule_inventory.json').read_text(encoding='utf-8'))
        self.assertEqual(d['display']['included_text_units'],list(range(5,41)))
        for x in d['text_units'][4:]:
            self.assertTrue(all(x[k] for k in ('explanation','implementation','example','application','qualification','anchor')))
        self.assertEqual(len(d['derived_tools']),6)
        self.assertTrue(all(x['implementation'] and x['example'] and x['application'] for x in d['derived_tools']))
        self.assertEqual(r.clepsydra()['nadika_water_palas'],F(1525,8))
        self.assertEqual(r.metrology(1,'nadika','kala'),F(201,20))
        self.assertEqual(r.metrology(31,'kastha','kala'),F(1,4))
        self.assertEqual(r.metrology(1,'kastha','gurvaksara'),5)
        self.assertEqual(r.UNITS['lunar_rtu'],F(305,67))
        self.assertEqual(r.DEITY['Krittika'],'Agni')
        self.assertIn('Ardra',r.UGRA)
        self.assertEqual(r.proportional(61,62,183),186)
        self.assertEqual(r.yuga_constants()['schematic_lagnas'],49545)
        self.assertEqual(r.daylight(183),18)
        self.assertEqual(c.state(183)['sun_nak'],'Ashlesha')
        self.assertEqual(r.visuva(1)['day'],F(183,2))
        self.assertEqual(r.seasonal_y11(8)['day'],427)
        self.assertEqual(r.parvan_end(37)['instant'],546+F(6,124))
        self.assertTrue(r.ritual_parvan(37)['omit'])
        self.assertEqual(r.parvarasi(3,9,1),93)
        self.assertEqual(r.quarter_asterism_rule(31)['elapsed_lunar_sectors'],F(1809,4))
        self.assertEqual(r.bhamsa(93),(31,93))
        self.assertEqual(r.navaka(93)['rising_parts'],31)
        self.assertEqual(r.javadi(93),'Bharani')
        self.assertEqual(r.bhadanakala(93)['exact_start'],1371+F(447,603))
        self.assertEqual(r.tithi_nak(36,10)['exact'],'Anuradha')
        self.assertEqual(r.daily_bhadana(93,8)['shortcut_kala'],503)
        self.assertEqual(r.tithi_end_parts(93,8),46)
        self.assertEqual(r.solar_sector_rule(93,8),101+F(103,124))
        self.assertEqual(r.solar_nak_start(93,8),F(12322,9))
        self.assertEqual(r.sidereal_correction(122)['exact_parts'],F(124,3))
        self.assertEqual(c.event('month',30),F(27450,31))
        self.assertEqual(r.rtusesa_half_tithi(93)['season_remaining_tithis'],31)
        self.assertEqual(r.daylight(c.event('parvan',93)),15)
        self.assertTrue(r.upavasatha_observation(29,'just_after')['eligible'])
        self.assertEqual(c.state(61)['elongation_deg'],'24')
        self.assertEqual(r.corrected_clock(1831,True),1830)
