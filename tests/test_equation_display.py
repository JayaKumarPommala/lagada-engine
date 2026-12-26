import json,unittest
from pathlib import Path
from html.parser import HTMLParser
root=Path(__file__).resolve().parents[1]
class EquationDisplayTests(unittest.TestCase):
    def test_rendered_equations(self):
        h=(root/'docs/index.html').read_text(encoding='utf-8')
        inv=json.loads((root/'docs/data/rule_inventory.json').read_text(encoding='utf-8'))
        rows=[r for r in inv['text_units']+inv['derived_tools'] if r.get('math_display')]
        self.assertGreaterEqual(len(rows),30)
        for r in rows:
            self.assertTrue(r['math_display']['equations'])
            self.assertIn('id="'+r['anchor']+'"',h)
        self.assertIn('<mfrac><mi>B</mi><mn>60</mn></mfrac>',h)
        self.assertIn('<mo>⌊</mo>',h)
        self.assertNotIn('data-nav-group="Calendrical rules"',h)
        self.assertNotIn('>All rules</a>',h)
        self.assertIn('class="equation-line"><math',h)
        self.assertNotIn('.worked-example math{display:block',h)
