import json, unittest
from pathlib import Path
class GrammarAuditTests(unittest.TestCase):
    def test_devanagari_and_notes(self):
        root=Path(__file__).resolve().parents[1]
        rows=json.loads((root/'docs/data/verse_corpus.json').read_text(encoding='utf-8'))['records']
        self.assertEqual(len(rows),81)
        for row in rows:
            self.assertEqual(row['script'],'Devanagari')
            self.assertFalse(any('a'<=c.lower()<='z' for c in row['text']))
            if row.get('grammar_audit'):
                g=row['grammar_audit']
                self.assertTrue(all(g[k] for k in ('padaccheda','anvaya','morphology','equation','interpretation','reading_status')))
                self.assertIn(g['reading_status'],('resolved','partial','unresolved','parallel-only'))
        for key in ('Y20','Y22','Y23','Y25','Y40','Y41','R31'):
            self.assertTrue(next(r for r in rows if r['id']==key).get('grammar_audit'))
        html=(root/'docs/index.html').read_text(encoding='utf-8')
        self.assertEqual(html.count('lang="sa-Deva" style="font-size:1.22rem;line-height:1.9"'),81)
