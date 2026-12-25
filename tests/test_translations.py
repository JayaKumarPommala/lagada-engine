import json, unittest
from pathlib import Path
from html.parser import HTMLParser
class TranslationTests(unittest.TestCase):
    def test_translation_inventory(self):
        root=Path(__file__).resolve().parents[1]
        rows=json.loads((root/'docs/data/verse_corpus.json').read_text(encoding='utf-8'))['records']
        self.assertEqual(len(rows),81)
        self.assertTrue(all(r['translation_en']['text'] and r['translation_en']['status'] for r in rows))
        html=(root/'docs/corpus.html').read_text(encoding='utf-8')
        self.assertEqual(html.count('class="translation-text"'),81)
        self.assertEqual(html.count('class="sanskrit-column"'),81)
