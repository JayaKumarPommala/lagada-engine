"""Registry integrity and exact arithmetic regression tests."""
import json, unittest
from pathlib import Path
from fractions import Fraction as F
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class Rows(HTMLParser):
    def __init__(self):
        super().__init__(); self.records=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article' and 'data-pattern-id' in a:self.records.append(a['data-pattern-id'])
class PatternRegistryTests(unittest.TestCase):
    def test_registry(self):
        x=json.loads((ROOT/'docs/data/pattern_registry.json').read_text())
        records=x['records']; ids=[r['id'] for r in records]
        self.assertEqual(len(ids),42)
        self.assertEqual(set(ids),{f'P{i:02}' for i in range(1,33)}|{f'MB-P{i:02}' for i in range(1,11)})
        self.assertEqual(x['categories'],['Arithmetic','Modular','Binary','Metrology','Temporal','Symmetry','Textual','Diagnostics'])
        page=Rows();page.feed((ROOT/'docs/index.html').read_text())
        self.assertCountEqual(page.records,ids)
        md=(ROOT/'docs/pattern_registry.md').read_text()
        for r in records:
            self.assertIn(r['category'],x['categories'])
            self.assertIn('### '+r['id']+' —',md)
            self.assertTrue(all(r[k] for k in ('formula','domain','units','source','limitations','verification')))
            if r['id'].startswith('MB-'):self.assertEqual(r['status'],'provisional_epic')
    def test_arithmetic(self):
        for y in range(1001):
            m,r=divmod(12*y,30)
            self.assertEqual((12*(y+5))%30,r)
            self.assertEqual((12*(y+5))//30,m+2)
            self.assertEqual(2*r==12,y%5==3)
            for n in (60,61,62,67):
                l=F(1830,n)
                self.assertEqual(F(y*n,155)*l,F(366*y,31))
                self.assertEqual(F(2*y,5)*l,F(732*y,n))
                self.assertEqual(6-l/5,F(6*(n-61),n))
        for p in range(125):
            self.assertEqual((73*p)%124,(11*p+62*(p&1))%124)
        for q in range(5):
            self.assertEqual((94*31*q)%124,62*(q&1))
            self.assertEqual((73*31*q)%124,31*(q&3))
        self.assertEqual(len({5*i%27 for i in range(27)}),27)
        self.assertTrue(all(11*(5*i%27)%27==i for i in range(27)))
