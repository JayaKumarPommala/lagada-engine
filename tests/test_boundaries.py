import sys,unittest,json,logging
from fractions import Fraction as F
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import lagadha as c
import lagadha_rules as r
from lagadha_observation import assess
from lagadha_logging import JsonFormatter
class BoundaryTests(unittest.TestCase):
    def test_signed_fractional_days(self):
        for d in (F(-1830),F(-1,2),F(-1,10),F(0),F(61,62),F(1830),F(7320)):
            x=c.state(d);y=c.state(d+1830)
            for key in ('moon_nak','sun_nak','tithi_30','elongation_deg','daylight_muhurta','amanta','rtu'):self.assertEqual(x[key],y[key],(d,key))
            self.assertEqual(F(x['daylight_muhurta'])+F(x['night_muhurta']),30)
        self.assertEqual(c.anomalies('1/2'),c.anomalies(F(1,2)))
        self.assertEqual(c.state(.1),c.state('1/10'))
        self.assertEqual(c.state(-1)['tithi_30'],29)
    def test_invalid_input(self):
        for d in (True,float('nan'),float('inf'),'1/0','not a day',None):
            with self.assertRaises(ValueError):c.state(d)
        for i in (True,1.5):
            with self.assertRaises(ValueError):c.event('tithi',i)
            with self.assertRaises(ValueError):r.visuva(i)
        with self.assertRaises(ValueError):c.event('mars',0)
        with self.assertRaises(ValueError):c.extras(2,1)
        with self.assertRaises(ValueError):r.complete_extra_months(2,1)
        for n in (0,-1,7321,True,2.5):
            with self.assertRaises(ValueError):c.scan(n)
        with self.assertRaises(ValueError):r.proportional(0,1,2)
        with self.assertRaises(ValueError):r.upavasatha(29,'false')
        with self.assertRaises(ValueError):r.exact_positions(1,15)
    def test_epoch_and_observation(self):
        self.assertIsNone(r.syzygy_omission_indicator(0))
        self.assertEqual(sum(r.syzygy_omission_indicator(p) is True for p in range(1,125)),32)
        self.assertFalse(r.upavasatha(30,None))
        self.assertFalse(r.upavasatha_observation(30)['eligible'])
        rec={'type':'synthetic_test','source':'fixture','place':'test','sunrise':'2025-02-28T07:00:00+05:30','moonrise':'2025-02-28T01:33:00Z','tithi_at_sunrise':29,'precision_minutes':1}
        self.assertEqual(assess(rec,4)['delay_minutes'],3)
        for bad in ('2025-02-30T07:00:00+05:30','2025-02-28T07:00:00','2025-02-28T24:00:00Z','2025-02-28T07:00:00+24:00','2025-02-28T07:00:00+01:60'):
            with self.assertRaises(ValueError):assess(dict(rec,sunrise=bad))
        with self.assertRaises(ValueError):assess(rec,True)
    def test_log_shape(self):
        row=logging.LogRecord('lagadha.test',logging.INFO,'',1,'test.event',(),None);row.fields={'count':3}
        d=json.loads(JsonFormatter().format(row))
        self.assertEqual(d['event'],'test.event');self.assertEqual(d['fields']['count'],3);self.assertEqual(d['level'],'INFO')
