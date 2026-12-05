import json
import unittest

from ctfnotes import importer
from ctfnotes.store import NotesError


class ImporterTests(unittest.TestCase):
    def test_bare_list(self):
        items = importer.parse(json.dumps([{"name": "A", "category": "web", "points": 10}]))
        self.assertEqual(items, [("A", "web", 10)])

    def test_ctfd_shape_uses_value(self):
        text = json.dumps({"success": True, "data": [{"name": "B", "category": "pwn", "value": 300}]})
        self.assertEqual(importer.parse(text), [("B", "pwn", 300)])

    def test_challenges_key_and_defaults(self):
        self.assertEqual(importer.parse('{"challenges": [{"name": "C"}]}'), [("C", "misc", 0)])

    def test_export_shape(self):
        # what `export` writes: challenges as a mapping keyed by slug
        text = json.dumps({"event": "Demo", "challenges": {
            "baby-rsa": {"name": "Baby RSA", "category": "crypto", "points": 100}}})
        self.assertEqual(importer.parse(text), [("Baby RSA", "crypto", 100)])

    def test_errors(self):
        for bad in ("nope", "3", '[{"category": "x"}]', '[{"name": "A", "points": -1}]',
                    '[{"name": "A", "points": "10"}]', '[{"name": "A", "points": true}]'):
            with self.assertRaises(NotesError, msg=bad):
                importer.parse(bad)

    def test_import_skips_existing(self):
        data = {"event": "T", "created": "x", "challenges": {}}
        added, skipped = importer.import_into(data, [("A", "web", 1), ("B", "web", 2)])
        self.assertEqual((added, skipped), (["A", "B"], []))
        added, skipped = importer.import_into(data, [("a", "web", 1), ("C", "web", 3)])
        self.assertEqual((added, skipped), (["C"], ["a"]))


if __name__ == "__main__":
    unittest.main()
