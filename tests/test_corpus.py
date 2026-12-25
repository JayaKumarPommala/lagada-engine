import json,unittest
from pathlib import Path
class CorpusTest(unittest.TestCase):
    def test_inventory(self):
        d=json.loads((Path(__file__).resolve().parents[1]/'docs'/'data'/'verse_corpus.json').read_text(encoding='utf-8'))
        rows=d['records']; ids={r['id'] for r in rows}
        self.assertEqual(len(rows),81)
        self.assertEqual(ids,{f'R{i}' for i in range(1,37)}|{f'Y{i}' for i in range(1,44)}|{'Y4-0','Y42-0'})
        self.assertTrue(all(r['text'] and r['witness'] and 23<=r['printed_page']<=31 for r in rows))
        for r in rows:
            if r['parallel']: self.assertIn(r['parallel'],ids)
        h=(Path(__file__).resolve().parents[1]/'docs'/'index.html').read_text(encoding='utf-8')
        self.assertEqual(h.count('class="panel verse-record"'),81)
        self.assertNotIn('href="../src/',h)
        self.assertNotIn('href="../tests/',h)
