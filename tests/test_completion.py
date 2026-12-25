import unittest,sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import lagadha_rules as r
class CompletionTests(unittest.TestCase):
    def test_source_examples(self):
        self.assertEqual([r.parvan_end(p)['bhaga'] for p in (37,43,54,68)],[6,74,116,68])
        self.assertEqual(r.sidereal_correction(122)['shortcut_parts'],41)
        self.assertEqual(r.seasonal_shortcut(93)['remaining_mod_62'],31)
        self.assertEqual(r.seasonal_shortcut(92)['accumulated_half_tithis'],46)
        self.assertEqual(r.solar_entry_shortcut(93,8)['total_complement'],F(206,9))
        self.assertEqual(r.clepsydra()['nadika_adhaka'],F(61,16))
        self.assertEqual(r.proportional(124,1830,37),r.parvan_end(37)['instant'])
        self.assertEqual(r.adhika_parvarasi(1,0),60)
        self.assertEqual(r.adhika_parvarasi(2,1),123)
    def test_exhaustive(self):
        for p in range(1,125):
            x=r.nak_entry_classification(p)
            if x['text_tithi_guarantee'] and not x['start_at_boundary']: self.assertTrue(x['exact_in_ending_tithi'])
            if x['text_previous_day_guarantee']: self.assertLess(x['exact_day_offset'],0)
            self.assertEqual(r.bhadanakala(p)['shortcut_kala'],r.bhadanakala(p)['exact_kala'])
            self.assertEqual(r.seasonal_shortcut(p)['remaining_mod_62'],r.seasonal_remainder(p))
            self.assertEqual(r.navaka(p)['rising_parts'],(-25*p)%124)
            for t in range(15):
                self.assertEqual(r.solar_entry_shortcut(p,t)['start'],r.solar_nak_start(p,t))
        rows=r.audit_data()
        self.assertEqual(len(rows),1860)
        self.assertEqual(sum(not x['nak_match'] for x in rows),363)
        self.assertEqual(sum(not x['entry_match'] for x in rows),363)
        self.assertEqual(len({x['nakshatra'] for x in r.mnemonic_register()}),27)
        self.assertEqual(sum(r.ritual_parvan(p)['omit'] is True for p in range(1,125)),32)
    def test_special_sequences(self):
        self.assertEqual([r.state(183*i)['moon_nak'] for i in range(10)],['Dhanishtha','Chitra','Ardra','Purva_Bhadrapada','Anuradha','Ashlesha','Ashvini','Purva_Ashadha','Uttara_Phalguni','Rohini'])
        self.assertEqual([r.state(61*i)['tithi_30'] for i in range(30)],[(62*i)%30+1 for i in range(30)])
        self.assertIsNone(r.upavasatha_observation(29)['eligible'])
        self.assertTrue(r.upavasatha_observation(29,'just_after')['eligible'])
        self.assertFalse(r.upavasatha_observation(29,'before')['eligible'])

    def test_y25_y14_and_lunar_seasons(self):
        for p in range(125):
            q=r.quarter_asterism_rule(p)
            self.assertEqual(q['elapsed_lunar_sectors'],r.exact_positions(p)['moon_sector'])
            for t in range(15):
                self.assertEqual(r.solar_sector_rule(p,t),r.exact_positions(p,t)['sun_sector'])
        self.assertEqual([r.quarter_asterism_rule(p)['lunar_parts'] for p in (31,62,93,124)],[31,62,93,0])
        self.assertEqual(r.lunar_season_state(1830)['elapsed_lunar_ayanas'],134)
        self.assertEqual(r.lunar_season_state(1830)['elapsed_lunar_rtus'],402)
        self.assertEqual(r.tithi_nak(36,10)['mnemonic'],'Jyeshtha')
        self.assertEqual(r.tithi_nak(36,10)['exact'],'Anuradha')
        self.assertEqual(r.tithi_nak(36,10)['exact_amsa'],114)

    def test_textual_audit(self):
        x=r.parvan_entry_audit(93)
        self.assertEqual(x['exact_threshold_parts'],F(603,5))
        self.assertEqual(x['nak_entry'],1371+F(447,603))
        self.assertTrue(x['entry_previous_civil_day'])
        self.assertTrue(x['entry_in_ending_tithi'])
        self.assertTrue(x['converse_disagrees'])
        self.assertEqual(r.rtusesa_half_tithi(124)['raw_half_tithi_accumulation'],62)
        self.assertEqual(r.rtusesa_half_tithi(93)['season_remaining_tithis'],31)
        self.assertEqual(r.daylight_example_audit(54)['seasonal_day_argument'],F(2013,31))
        self.assertEqual(r.daylight_example_audit(54)['exact_daylight_muhurta'],F(438,31))

    def test_five_difficult_readings(self):
        self.assertEqual(r.seasonal_y11(8)['current_tithi_30'],15)
        self.assertEqual(r.seasonal_y11(16)['day'],915)
        self.assertEqual(r.seasonal_y11(30)['elapsed_tithis'],1798)
        q=r.y14_quarter_table()
        self.assertEqual([x['day_parts'] for x in q],[0,62,0,62,0])
        self.assertEqual([x['lunar_parts'] for x in q],[0,31,62,93,0])
        self.assertEqual([x['elapsed_lunar_sectors'] for x in q],[0,F(1809,4),F(1809,2),F(5427,4),1809])
        v=r.y30_relations()
        self.assertEqual(v['parvans'],124)
        self.assertEqual(v['lunar_ayanas'],134)
        self.assertEqual(v['kasthas_per_kala']*r.UNITS['kastha'],r.UNITS['kala'])
        rows=[r.sidereal_rounding_audit(d) for d in range(367)]
        self.assertTrue(all(x['exact_parts']==x['continuous_identity'] for x in rows))
        self.assertEqual(rows[122]['exact_parts'],F(124,3))
        self.assertEqual(rows[122]['rounded_third_plus_step'],41)
        self.assertEqual(rows[183]['exact_parts'],62)
        self.assertEqual(rows[366]['exact_parts'],124)
        self.assertEqual(sum(x['rounded_third_plus_step']==x['rounded_exact'] for x in rows),185)
        self.assertEqual(sum(x['floor_third_plus_step']==x['rounded_exact'] for x in rows),83)
